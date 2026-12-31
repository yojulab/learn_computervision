"""ch06 Step 03: VLM 자동 라벨 후보 엔트로피 트리아지 및 임베딩 코사인 중복·이상치 제거.

[기능 목적]
VLM/Foundation 모델이 대량으로 생성한 자동 라벨 후보(`data/annotations/auto_label_candidates.jsonl`)를
그대로 학습에 투입하면 불확실한 오라벨, 근접 중복(Data Leakage 유발), 분포 외 이상치가
모델 성능을 저하시킵니다.
1) 섀넌 엔트로피 + 최대 신뢰도 기반 3단 트리아지(Auto-Accept / Human-Review / Discard),
2) 임베딩 코사인 유사도 기반 근접 중복 제거,
3) 클러스터 중심 거리 Z-score 기반 이상치 클리닝을 순차 수행합니다.

[핵심 수식/원리]
1. 섀넌 엔트로피(불확실성 측정):
   H(p) = - sum_k p_k * log(p_k)
   - `max(p) >= 0.85` 이고 `H(p) <= 0.65` -> `auto_accept`
   - `max(p) < 0.40` -> `low_conf_discard`
   - 나머지 애매한 구간 -> `human_review` (능동 학습/인간 검수 우선순위)
2. 코사인 유사도 중복 제거:
   sim(u_i, u_j) = u_i^T u_j >= 0.98 (단위 정규화 벡터 내적)
3. 임베딩 중심 L2 거리 Z-score 이상치:
   z_k = (||u_k - mu||_2 - mean(d)) / std(d) > 2.0

[01_beginner.py / 02_expert.py 와의 연결점]
- `02_expert.py`의 `triage_and_clean_jsonl()` 데이터 중심 AI(Data-Centric AI) 파이프라인을
  검수 대상 ID·중복 ID·이상치 ID 상세 출력과 함께 독립 실행합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import ensure_lecture_dataset, load_jsonl
from shared.env_config import measure_latency, print_report, seed_everything


def _triage_and_clean_details(
    rows: list[dict],
    conf_high: float = 0.85,
    entropy_max: float = 0.65,
    dup_thresh: float = 0.98,
    outlier_z: float = 2.0,
) -> tuple[dict, np.ndarray, np.ndarray]:
    """엔트로피 트리아지, 코사인 중복 제거, 임베딩 Z-score 이상치 탐지 결과와 배열을 반환합니다."""
    probs = np.asarray([r["probs"] for r in rows], dtype=np.float32)
    embs = np.asarray([r["embedding"] for r in rows], dtype=np.float32)

    # [1단계] 예측 확률의 최대 신뢰도와 섀넌 엔트로피 계산 및 3단 트리아지 분류
    p = np.clip(probs, 1e-8, 1.0)
    ent = -np.sum(p * np.log(p), axis=1)
    max_p = np.max(p, axis=1)

    auto_mask = (max_p >= conf_high) & (ent <= entropy_max)
    discard_mask = max_p < 0.40
    review_mask = ~(auto_mask | discard_mask)
    review_ids = [rows[i]["sample_id"] for i in np.where(review_mask)[0]]

    # [2단계] L2 정규화 임베딩의 코사인 유사도 행렬로 근접 중복 쌍 제거
    norms = np.linalg.norm(embs, axis=1, keepdims=True)
    unit = embs / np.maximum(norms, 1e-8)
    sim = unit @ unit.T
    np.fill_diagonal(sim, -1.0)

    n = len(rows)
    keep = np.ones(n, dtype=bool)
    dup_ids: list[str] = []
    for i in range(n):
        if not keep[i]:
            continue
        for j in range(i + 1, n):
            if keep[j] and sim[i, j] >= dup_thresh:
                keep[j] = False
                dup_ids.append(rows[j]["sample_id"])

    # [3단계] 중복 제거 후 남은 임베딩 중심에서의 거리 Z-score로 분포 외 이상치 탐지
    kept_idx = np.where(keep)[0]
    centroid = unit[kept_idx].mean(axis=0)
    dists = np.linalg.norm(unit[kept_idx] - centroid, axis=1)
    z = (dists - dists.mean()) / max(float(dists.std()), 1e-8)
    outlier_ids = [rows[int(kept_idx[k])]["sample_id"] for k in range(len(kept_idx)) if z[k] > outlier_z]

    summary = {
        "total_candidates": n,
        "mean_entropy": round(float(ent.mean()), 4),
        "triage": {
            "auto_accept": int(auto_mask.sum()),
            "human_review": int(review_mask.sum()),
            "low_conf_discard": int(discard_mask.sum()),
        },
        "human_review_sample_ids": review_ids,
        "dedup_removed": len(dup_ids),
        "dedup_removed_ids": dup_ids,
        "outliers_removed": len(outlier_ids),
        "outlier_removed_ids": outlier_ids,
        "clean_remaining": int(len(kept_idx) - len(outlier_ids)),
    }
    return summary, ent, sim


def triage_and_clean_jsonl(
    rows: list[dict],
    conf_high: float = 0.85,
    entropy_max: float = 0.65,
    dup_thresh: float = 0.98,
    outlier_z: float = 2.0,
) -> dict:
    """엔트로피 트리아지, 코사인 중복 제거, 임베딩 Z-score 이상치 탐지를 순차 수행합니다."""
    summary, _, _ = _triage_and_clean_details(
        rows, conf_high=conf_high, entropy_max=entropy_max, dup_thresh=dup_thresh, outlier_z=outlier_z
    )
    return summary


def run_step() -> dict:
    """auto_label_candidates.jsonl 로드 후 트리아지 및 클리닝 결과 반환."""
    seed_everything(42)
    ensure_lecture_dataset()

    with measure_latency() as timer:
        candidates = load_jsonl("data/annotations/auto_label_candidates.jsonl")
        summary, ent, sim = _triage_and_clean_details(candidates)

    # [4단계] 트리아지 분포·샘플 엔트로피·코사인 유사도 행렬·클리닝 단계 차트 저장
    triage = summary["triage"]
    out_path = plot_and_show_panels(
        [
            {
                "title": "1. Triage Classification",
                "x": ["AutoAccept", "Review", "Discard"],
                "y": [triage["auto_accept"], triage["human_review"], triage["low_conf_discard"]],
                "kind": "bar",
            },
            {
                "title": "2. Sample Shannon Entropy",
                "x": list(range(len(ent))),
                "y": [round(float(v), 4) for v in ent],
                "kind": "bar",
            },
            {"title": "3. Embedding Cosine Similarity", "image": np.clip(sim, -1.0, 1.0), "cmap": "viridis"},
            {
                "title": "4. Cleaning Pipeline Counts",
                "x": ["Total", "AfterDedup", "CleanFinal"],
                "y": [
                    summary["total_candidates"],
                    summary["total_candidates"] - summary["dedup_removed"],
                    summary["clean_remaining"],
                ],
                "kind": "bar",
            },
        ],
        out_name="ch09_step03_vlm_triage_dedup.png",
        suptitle="ch09 Step 03: VLM Auto-Label Entropy Triage, Dedup & Outlier Filtering",
    )

    return {
        "step": "step03",
        "feature": "vlm_autolabel_triage_dedup",
        **summary,
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch06 Step 03: VLM Auto-Label Triage & Dedup", run_step())
