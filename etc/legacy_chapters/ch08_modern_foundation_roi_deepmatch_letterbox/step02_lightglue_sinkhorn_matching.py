"""ch05 Step 02: LightGlue 스타일 교차 어텐션 + 로그-Sinkhorn Dustbin 매칭 vs Greedy NN.

[기능 목적]
실제 특징점 매칭 환경에서는 참 대응쌍(True Pair) 외에 배경·반복 패턴에 의한
미매칭 이상치(Distractor/Outlier)가 항상 섞여 있습니다.
단순 최근접 이웃(Greedy NN)은 모든 점에 강제로 짝을 지어 오매칭이 발생하지만,
LightGlue 스타일 교차 어텐션(Cross-Attention)과 미매칭 Dustbin 행/열을 포함한
로그-Sinkhorn 이중 확률 정규화는 이상치를 Dustbin으로 흡수·기각해 정밀도를 극대화합니다.

[핵심 수식/원리]
1. 교차 어텐션 문맥 보강:
   a_ctx = norm(a + 0.35 * softmax(a @ b^T / sqrt(d)) @ b)
2. Dustbin 확장 점수 행렬 `(M+1) x (N+1)`:
   S[:M, :N] = 6.0 * (a_ctx @ b_ctx^T)
   S[M, :N] = S[:M, N] = dustbin_score
3. 로그-Sinkhorn 반복 정규화(행/열 합 -> 1인 이중 확률 행렬 근사):
   log P <- log P - logsumexp(log P, axis=1)
   log P <- log P - logsumexp(log P, axis=0)
4. 상호 최고 확률(Mutual Argmax) + 임계치(`>= 0.25`) 필터링으로 최종 매칭 확정.

[01_beginner.py / 02_expert.py 와의 연결점]
- `02_expert.py`의 `lightglue_sinkhorn_match()`를 정밀도·재현율·이상치 기각률 분석과 함께 독립 실행합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import plot_and_show_panels
from shared.env_config import measure_latency, print_report, seed_everything


def _softmax_rows(x: np.ndarray) -> np.ndarray:
    z = x - x.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / np.maximum(e.sum(axis=-1, keepdims=True), 1e-8)


def _compute_lightglue_sinkhorn(
    desc_a: np.ndarray,
    desc_b: np.ndarray,
    dustbin: float = 0.25,
    iters: int = 15,
) -> tuple[list[tuple[int, int]], list[tuple[int, int]], float, np.ndarray, np.ndarray, np.ndarray]:
    """교차 어텐션·로그-Sinkhorn 매칭 결과와 시각화용 유사도/확률 행렬을 함께 반환합니다."""
    # [1단계] L2 정규화 및 고전 Greedy Nearest-Neighbor 매칭 (이상치 기각 기능 없음)
    a = desc_a / np.maximum(np.linalg.norm(desc_a, axis=1, keepdims=True), 1e-8)
    b = desc_b / np.maximum(np.linalg.norm(desc_b, axis=1, keepdims=True), 1e-8)
    raw_sim = a @ b.T
    classic_matches = [(i, int(np.argmax(raw_sim[i]))) for i in range(len(a))]

    # [2단계] 양방향 교차 어텐션으로 전역 문맥을 디스크립터에 주입
    attn_a = _softmax_rows(a @ b.T / np.sqrt(a.shape[1])) @ b
    attn_b = _softmax_rows(b @ a.T / np.sqrt(b.shape[1])) @ a
    a_ctx = a + 0.35 * attn_a
    b_ctx = b + 0.35 * attn_b
    a_ctx /= np.maximum(np.linalg.norm(a_ctx, axis=1, keepdims=True), 1e-8)
    b_ctx /= np.maximum(np.linalg.norm(b_ctx, axis=1, keepdims=True), 1e-8)

    # [3단계] Dustbin 행/열을 추가한 로그-Sinkhorn 이중 확률 정규화
    m, n = len(a_ctx), len(b_ctx)
    scores = a_ctx @ b_ctx.T
    log_p = np.full((m + 1, n + 1), dustbin, dtype=np.float64)
    log_p[:m, :n] = scores * 6.0
    log_p[m, n] = 0.0

    for _ in range(iters):
        row_max = log_p.max(axis=1, keepdims=True)
        log_p -= np.log(np.maximum(np.exp(log_p - row_max).sum(axis=1, keepdims=True), 1e-12)) + row_max
        col_max = log_p.max(axis=0, keepdims=True)
        log_p -= np.log(np.maximum(np.exp(log_p - col_max).sum(axis=0, keepdims=True), 1e-12)) + col_max

    # [4단계] 상호 일관성(Mutual Check) + 확률 임계값 기반 매칭 추출
    probs = np.exp(log_p[:m, :n])
    dustbin_probs = np.exp(log_p[:m, n])
    lg_matches: list[tuple[int, int]] = []
    for i in range(m):
        j = int(np.argmax(probs[i]))
        if int(np.argmax(probs[:, j])) == i and probs[i, j] >= 0.25:
            lg_matches.append((i, j))

    # 이상치(인덱스 20..27)의 평균 Dustbin 할당 확률
    outlier_dustbin_prob = float(np.mean(dustbin_probs[20:])) if m > 20 else 0.0
    return classic_matches, lg_matches, outlier_dustbin_prob, raw_sim, probs, dustbin_probs


def lightglue_sinkhorn_match(
    desc_a: np.ndarray,
    desc_b: np.ndarray,
    dustbin: float = 0.25,
    iters: int = 15,
) -> tuple[list[tuple[int, int]], list[tuple[int, int]], float]:
    """고전 Greedy NN과 LightGlue 스타일 교차 어텐션 + 로그-Sinkhorn 매칭을 수행합니다."""
    classic_matches, lg_matches, outlier_dustbin_prob, _, _, _ = _compute_lightglue_sinkhorn(
        desc_a, desc_b, dustbin=dustbin, iters=iters
    )
    return classic_matches, lg_matches, outlier_dustbin_prob


def run_step(dustbin_score: float = 0.25, sinkhorn_iters: int = 15) -> dict:
    """20쌍의 참 매칭 + 8개의 미매칭 이상치에 대한 매칭 정밀도·재현율 비교."""
    seed_everything(42)
    rng = np.random.default_rng(42)

    with measure_latency() as timer:
        # [1단계] 32차원 디스크립터 생성 (앞 20개 참 대응쌍 + 뒤 8개 미매칭 이상치)
        n_true, n_dist = 20, 8
        base_desc = rng.normal(0.0, 1.0, size=(n_true, 32))
        desc_a = np.vstack([base_desc, rng.normal(0.0, 1.0, size=(n_dist, 32))])
        desc_b = np.vstack([base_desc + rng.normal(0.0, 0.12, size=(n_true, 32)), rng.normal(0.0, 1.0, size=(n_dist, 32))])

        # [2단계] Greedy NN vs LightGlue Sinkhorn 매칭 수행
        classic_m, lg_m, outlier_dustbin_prob, raw_sim, sinkhorn_probs, dustbin_probs = _compute_lightglue_sinkhorn(
            desc_a, desc_b, dustbin=dustbin_score, iters=sinkhorn_iters
        )

        # [3단계] 정밀도(Precision) 및 재현율(Recall) 계산
        true_set = {(i, i) for i in range(n_true)}
        tp_classic = sum(1 for m in classic_m if m in true_set)
        tp_lg = sum(1 for m in lg_m if m in true_set)

        prec_classic = tp_classic / max(len(classic_m), 1)
        prec_lg = tp_lg / max(len(lg_m), 1)
        rec_classic = tp_classic / n_true
        rec_lg = tp_lg / n_true

    # [4단계] 원시 유사도·Sinkhorn 이중확률 행렬·Dustbin 확률·정밀도/재현율 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Raw Cosine Similarity", "image": raw_sim, "cmap": "viridis"},
            {"title": "2. Sinkhorn Prob Matrix", "image": sinkhorn_probs, "cmap": "viridis"},
            {
                "title": "3. Dustbin Prob (20..27 Outliers)",
                "x": list(range(len(dustbin_probs))),
                "y": [round(float(v), 4) for v in dustbin_probs],
                "kind": "bar",
            },
            {
                "title": "4. Matching Precision",
                "x": ["Classic NN", "LightGlue"],
                "y": [round(prec_classic, 4), round(prec_lg, 4)],
                "kind": "bar",
            },
            {
                "title": "5. Matching Recall",
                "x": ["Classic NN", "LightGlue"],
                "y": [round(rec_classic, 4), round(rec_lg, 4)],
                "kind": "bar",
            },
        ],
        out_name="ch08_step02_lightglue_sinkhorn.png",
        suptitle="ch08 Step 02: LightGlue Cross-Attention + Log-Sinkhorn Dustbin Matching",
    )

    return {
        "step": "step02",
        "feature": "lightglue_sinkhorn_matching",
        "benchmark_setup": {"true_pairs": n_true, "distractors": n_dist, "dim": 32},
        "dustbin_score": dustbin_score,
        "sinkhorn_iters": sinkhorn_iters,
        "matching_counts": {"classic_nn": len(classic_m), "lightglue_sinkhorn": len(lg_m)},
        "matching_precision": {"classic_nn": round(prec_classic, 4), "lightglue_sinkhorn": round(prec_lg, 4)},
        "matching_recall": {"classic_nn": round(rec_classic, 4), "lightglue_sinkhorn": round(rec_lg, 4)},
        "outlier_mean_dustbin_prob": round(outlier_dustbin_prob, 4),
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch05 Step 02: LightGlue Sinkhorn Matching", run_step())
