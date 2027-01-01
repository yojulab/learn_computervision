"""ch03 Step 03: COCO JSON 클래스 분포 집계, 불균형 비율(Imbalance Ratio) 및 엔트로피 진단.

기능 목적:
    1. COCO 인스턴스 어노테이션(`data/annotations/coco_instances.json`)을 읽어
       카테고리 ID를 클래스명으로 매핑하고 클래스별 샘플 빈도를 집계합니다.
    2. 최다 클래스 대비 최소 클래스의 비율인 불균형 비율(Imbalance Ratio)을 계산합니다.
    3. 분포의 편중도를 정보이론적 샤논 엔트로피(Shannon Entropy, bits)와
       완전 균등 분포의 최대 엔트로피(log2 K) 대비 균형 지수(Balance Ratio)로 진단합니다.

핵심 수식/원리:
    - 불균형 비율(Imbalance Ratio): IR = max_c(N_c) / min_c(N_c)
    - 샤논 엔트로피: H(p) = - Σ_c p_c · log2(p_c)  [bits],  최대값 H_max = log2(K)
    - 정규화 균형 지수: J = H(p) / H_max ∈ [0, 1]  (1.0에 가까울수록 클래스 분포가 균일함)

기존 코드와의 연결점:
    - `02_expert.py`의 `analyze_and_resample_coco()` 중 분포 진단(집계, Imbalance Ratio, Entropy) 파트를
      독립적인 데이터 감사(Data Audit) 스크립트로 분리했습니다.
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import ensure_lecture_dataset, load_json
from shared.env_config import print_report, seed_everything


def diagnose_coco_imbalance(coco: dict) -> dict[str, object]:
    """COCO JSON의 클래스별 빈도, 불균형 비율(IR), 샤논 엔트로피를 계산합니다."""
    id_to_name = {c["id"]: c["name"] for c in coco["categories"]}
    counts = Counter(id_to_name[ann["category_id"]] for ann in coco["annotations"])
    sorted_counts = dict(sorted(counts.items()))

    total = sum(sorted_counts.values())
    num_classes = len(sorted_counts)
    probs = np.array([c / total for c in sorted_counts.values()], dtype=np.float64)

    entropy_bits = float(-np.sum(probs * np.log2(np.clip(probs, 1e-12, 1.0))))
    max_entropy_bits = float(np.log2(max(num_classes, 1)))
    imbalance_ratio = float(max(sorted_counts.values()) / max(min(sorted_counts.values()), 1))

    majority_class = max(sorted_counts, key=lambda k: sorted_counts[k])
    minority_class = min(sorted_counts, key=lambda k: sorted_counts[k])

    return {
        "total_annotations": total,
        "num_classes": num_classes,
        "class_counts": sorted_counts,
        "class_proportions": {k: round(v / total, 4) for k, v in sorted_counts.items()},
        "majority_class": majority_class,
        "minority_class": minority_class,
        "imbalance_ratio": round(imbalance_ratio, 3),
        "shannon_entropy_bits": round(entropy_bits, 4),
        "max_entropy_bits": round(max_entropy_bits, 4),
        "normalized_balance_score": round(entropy_bits / max(max_entropy_bits, 1e-9), 4),
    }


def run_step() -> dict:
    """ch03 Step 03 독립 실습을 실행하고 COCO 클래스 불균형 진단 지표를 반환합니다."""
    seed_everything(42)
    ensure_lecture_dataset()

    # [1단계] COCO 인스턴스 어노테이션 로드
    coco = load_json("data/annotations/coco_instances.json")

    # [2단계] 클래스 빈도, 불균형 비율 및 엔트로피 진단
    metrics = diagnose_coco_imbalance(coco)

    # [3단계] 클래스 빈도·비율·엔트로피 균형 지표 다중 패널 차트 저장
    classes = list(metrics["class_counts"].keys())  # type: ignore[union-attr]
    out_path = plot_and_show_panels(
        [
            {
                "title": "1. COCO Class Counts",
                "x": classes,
                "y": [metrics["class_counts"][c] for c in classes],  # type: ignore[index]
                "kind": "bar",
            },
            {
                "title": "2. Class Proportions",
                "x": classes,
                "y": [metrics["class_proportions"][c] for c in classes],  # type: ignore[index]
                "kind": "bar",
            },
            {
                "title": "3. Shannon Entropy (bits)",
                "x": ["Observed H(p)", "Uniform Max"],
                "y": [float(metrics["shannon_entropy_bits"]), float(metrics["max_entropy_bits"])],
                "kind": "bar",
            },
            {
                "title": "4. Imbalance vs Balance Score",
                "x": ["Imbalance Ratio", "Balance Score"],
                "y": [float(metrics["imbalance_ratio"]), float(metrics["normalized_balance_score"])],
                "kind": "bar",
            },
        ],
        out_name="ch06_step03_class_imbalance.png",
        suptitle="ch06 Step 03: COCO Class Imbalance & Shannon Entropy Audit",
    )

    return {
        "step": "step03_class_imbalance_metrics",
        "feature": "COCO class distribution, Imbalance Ratio & Shannon Entropy diagnosis",
        "source_json": "data/annotations/coco_instances.json",
        **metrics,
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch03 Step 03: Class Imbalance & Entropy Diagnosis", run_step())
