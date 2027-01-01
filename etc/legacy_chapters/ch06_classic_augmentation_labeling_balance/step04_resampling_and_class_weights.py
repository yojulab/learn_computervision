"""ch03 Step 04: 오버샘플링·언더샘플링 시뮬레이션 및 역빈도 클래스 가중치 산출.

기능 목적:
    1. 불균형한 COCO 데이터셋(`normal=14, scratch=4, crack=2`)에 대해
       소수 클래스를 최다 클래스 수(14)에 맞춰 복제하는 **오버샘플링(Oversampling)**과
       다수 클래스를 최소 클래스 수(2)에 맞춰 축소하는 **언더샘플링(Undersampling)**을 시뮬레이션합니다.
    2. 데이터 수를 변경하지 않고 Cross-Entropy 손실 함수에 직접 반영할 수 있는
       **역빈도 클래스 가중치(Inverse Frequency Class Weights)**를 산출하고 평균 1.0으로 정규화합니다.

핵심 수식/원리:
    - 역빈도 가중치: w_c = N_total / (K · N_c),  정규화 가중치: w'_c = w_c / mean(w)
      → 소수 결함(`crack`) 오분류 패널티를 크게 부여해 모델이 다수 클래스(`normal`)만 찍는 편향을 방지합니다.
    - 오버샘플링은 전체 데이터 수를 늘려(14×3=42) 증강 결합이 필수이며,
      언더샘플링은 소수 기준(2×3=6)으로 줄어 정보 손실 위험이 있습니다.

기존 코드와의 연결점:
    - `02_expert.py`의 `analyze_and_resample_coco()` 중 리샘플링 및 가중치 산출 로직을
      독립적인 학습 불균형 보정 실습 스크립트로 분리했습니다.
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


def simulate_resampling_and_weights(coco: dict, seed: int = 42) -> dict[str, object]:
    """오버샘플링·언더샘플링 결과와 평균 1.0 정규화 역빈도 클래스 가중치를 계산합니다."""
    id_to_name = {c["id"]: c["name"] for c in coco["categories"]}
    counts = Counter(id_to_name[ann["category_id"]] for ann in coco["annotations"])
    total = sum(counts.values())
    num_classes = len(counts)

    # [1단계] 역빈도 클래스 가중치 w_c = N / (K * N_c) 계산 및 평균 1.0 정규화
    raw_w = {k: total / (num_classes * v) for k, v in counts.items()}
    mean_w = float(np.mean(list(raw_w.values())))
    class_weights = {k: round(v / mean_w, 4) for k, v in sorted(raw_w.items())}

    # 클래스별 어노테이션 ID 그룹화
    by_class: dict[str, list[int]] = {name: [] for name in sorted(counts)}
    for ann in coco["annotations"]:
        by_class[id_to_name[ann["category_id"]]].append(ann["id"])

    rng = np.random.default_rng(seed)

    # [2단계] 오버샘플링 시뮬레이션 (모든 클래스를 최다 빈도 target_max로 복원 추출 확장)
    target_max = max(counts.values())
    oversampled_ids: dict[str, list[int]] = {}
    for k, ids in by_class.items():
        extra = rng.choice(ids, size=target_max - len(ids), replace=True).tolist()
        oversampled_ids[k] = ids + extra
    oversampled_counts = {k: len(v) for k, v in oversampled_ids.items()}

    # [3단계] 언더샘플링 시뮬레이션 (모든 클래스를 최소 빈도 target_min으로 비복원 추출 축소)
    target_min = min(counts.values())
    undersampled_ids = {k: rng.choice(ids, size=target_min, replace=False).tolist() for k, ids in by_class.items()}
    undersampled_counts = {k: len(v) for k, v in undersampled_ids.items()}

    return {
        "raw_counts": dict(sorted(counts.items())),
        "raw_total": total,
        "oversampled_counts": oversampled_counts,
        "oversampled_total": sum(oversampled_counts.values()),
        "undersampled_counts": undersampled_counts,
        "undersampled_total": sum(undersampled_counts.values()),
        "class_weights": class_weights,
        "class_weights_mean": round(float(np.mean(list(class_weights.values()))), 4),
    }


def run_step() -> dict:
    """ch03 Step 04 독립 실습을 실행하고 리샘플링 및 가중치 결과를 반환합니다."""
    seed = seed_everything(42)
    ensure_lecture_dataset()

    coco = load_json("data/annotations/coco_instances.json")
    result = simulate_resampling_and_weights(coco, seed=seed)

    # [4단계] 원본 vs 오버/언더샘플링 분포 및 역빈도 가중치 비교 차트 저장
    classes = list(result["raw_counts"].keys())  # type: ignore[union-attr]
    out_path = plot_and_show_panels(
        [
            {
                "title": "1. Raw Counts (Imbalanced)",
                "x": classes,
                "y": [result["raw_counts"][c] for c in classes],  # type: ignore[index]
                "kind": "bar",
            },
            {
                "title": "2. Oversampled (Balanced Max)",
                "x": classes,
                "y": [result["oversampled_counts"][c] for c in classes],  # type: ignore[index]
                "kind": "bar",
            },
            {
                "title": "3. Undersampled (Balanced Min)",
                "x": classes,
                "y": [result["undersampled_counts"][c] for c in classes],  # type: ignore[index]
                "kind": "bar",
            },
            {
                "title": "4. Inverse-Freq Class Weights",
                "x": classes,
                "y": [result["class_weights"][c] for c in classes],  # type: ignore[index]
                "kind": "bar",
            },
        ],
        out_name="ch06_step04_resampling_weights.png",
        suptitle="ch06 Step 04: Oversampling, Undersampling & Class Weights",
    )

    return {
        "step": "step04_resampling_and_class_weights",
        "feature": "Oversampling, Undersampling simulation & Inverse-Frequency Cross-Entropy weights",
        "source_json": "data/annotations/coco_instances.json",
        **result,
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch03 Step 04: Resampling & Class Weights", run_step())
