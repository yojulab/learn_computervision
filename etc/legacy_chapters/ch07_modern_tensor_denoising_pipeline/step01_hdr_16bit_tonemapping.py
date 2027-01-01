"""ch04 Step 01: 16-bit HDR 산업 영상 로드, 백분위 클리핑 및 로그/감마 톤매핑.

[기능 목적]
실제 16-bit 센서 영상(`data/raw_16bit/industrial_hdr_16bit.png`, `uint16`, `0~65535`)을
무손실 디코딩한 뒤, 반사 핫픽셀(64000+)에 의해 암부 계조가 무너지는
단순 선형 스케일링(`x / 65535`)과 1~99% 백분위 클리핑 + 로그/감마 톤매핑의
동적 범위(Dynamic Range) 및 암부 대비 보존 성능을 비교합니다.

[핵심 수식/원리]
1. 단순 선형 스케일링:
   I_naive = I_16 / 65535.0
   -> 소수의 고휘도 핫픽셀 때문에 유효 신호 구간(예: 1200~9000)이 0.02~0.14 범위에 갇힘.
2. 백분위(1%~99%) 로버스트 정규화:
   I_pct = clip((I_16 - P_1) / max(P_99 - P_1, 1.0), 0, 1)
3. 로그 압축 + 감마 보정 톤매핑:
   I_log = log(1 + 9 * I_pct) / log(1 + 9)
   I_toned = (I_log) ** gamma   (gamma < 1.0 이면 암부 계조 확장)

[01_beginner.py / 02_expert.py 와의 연결점]
- `01_beginner.py`의 `naive` vs `pct` 비교를 기초로,
- `02_expert.py`의 `percentile_and_log_tonemap()` 함수를 독립 실행 가능한 단계별 실습으로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_hdr_16bit_image
from shared.env_config import measure_latency, print_report, seed_everything


def percentile_and_log_tonemap(
    hdr16: np.ndarray,
    low_pct: float = 1.0,
    high_pct: float = 99.0,
    gamma: float = 0.75,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, tuple[float, float]]:
    """16-bit HDR 배열에 대해 단순 선형 / 백분위 / 로그+감마 톤매핑을 순차 적용합니다."""
    # [1단계] 단순 최대치(65535) 기반 선형 스케일링: 핫픽셀 존재 시 암부가 0 근처로 압축됨
    naive = hdr16.astype(np.float32) / 65535.0

    # [2단계] 하위 1% ~ 상위 99% 백분위 경계 계산 및 이상치(스펙큘러 핫픽셀) 클리핑
    lo, hi = np.percentile(hdr16, [low_pct, high_pct])
    pct = np.clip((hdr16.astype(np.float32) - float(lo)) / max(float(hi - lo), 1.0), 0.0, 1.0)

    # [3단계] 로그 동적 범위 압축 후 감마(<1.0) 적용으로 어두운 결함/링 구조 대비 강조
    log_norm = np.log1p(pct * 9.0) / np.log1p(9.0)
    toned = np.power(np.clip(log_norm, 0.0, 1.0), gamma).astype(np.float32)
    return naive, pct, toned, (float(lo), float(hi))


def count_8bit_bins(img01: np.ndarray) -> int:
    """[0, 1] 부동소수점 영상을 8-bit(0~255)로 양자화했을 때 사용된 고유 계조 수 계산."""
    q = np.clip(img01 * 255.0, 0.0, 255.0).astype(np.uint8)
    return int(len(np.unique(q)))


def run_step() -> dict:
    """16-bit HDR 로드 및 톤매핑 대비/계조 보존 정량 지표 반환."""
    seed_everything(42)

    with measure_latency() as timer:
        # [1단계] 실제 16-bit 산업용 HDR PNG 로드 (uint16 무손실 디코딩 검증)
        hdr16 = load_hdr_16bit_image()

        # [2단계] 3가지 동적 범위 변환 수행
        naive, pct, toned, (p01, p99) = percentile_and_log_tonemap(hdr16, gamma=0.75)

        # [3단계] 8-bit 투영 시 계조 손실(고유 빈 수) 및 암부 표준편차(대비) 정량 비교
        bins_naive = count_8bit_bins(naive)
        bins_pct = count_8bit_bins(pct)
        bins_toned = count_8bit_bins(toned)

        # 좌측 어두운 배경 영역(x < 26)의 표준편차로 암부 디테일 보존력 확인
        dark_naive_std = float(naive[:, :26].std())
        dark_toned_std = float(toned[:, :26].std())

    # [4단계] 16-bit HDR 톤매핑 영상·히스토그램·고유 계조 수 비교 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Naive Linear (/65535)", "image": naive, "cmap": "gray"},
            {"title": "2. Percentile Clip (1-99%)", "image": pct, "cmap": "gray"},
            {"title": "3. Log + Gamma (0.75)", "image": toned, "cmap": "gray"},
            {"title": "4. Naive 8-bit Histogram", "hist_gray": np.clip(naive * 255.0, 0, 255).astype(np.uint8)},
            {"title": "5. Toned 8-bit Histogram", "hist_gray": np.clip(toned * 255.0, 0, 255).astype(np.uint8)},
            {
                "title": "6. Unique 8-bit Levels",
                "x": ["Naive", "Pct", "Log+Gam"],
                "y": [bins_naive, bins_pct, bins_toned],
                "kind": "bar",
            },
        ],
        out_name="ch07_step01_hdr16_tonemapping.png",
        suptitle="ch07 Step 01: 16-bit HDR Tone Mapping & Dynamic Range Preservation",
    )

    return {
        "step": "step01",
        "feature": "hdr_16bit_tonemapping",
        "hdr16_dtype": str(hdr16.dtype),
        "hdr16_shape": list(hdr16.shape),
        "hdr16_min_max": [int(hdr16.min()), int(hdr16.max())],
        "p01_p99_bounds": [round(p01, 2), round(p99, 2)],
        "contrast_std": {
            "naive": round(float(naive.std()), 4),
            "percentile": round(float(pct.std()), 4),
            "log_gamma_toned": round(float(toned.std()), 4),
        },
        "dark_region_std": {
            "naive": round(dark_naive_std, 4),
            "log_gamma_toned": round(dark_toned_std, 4),
        },
        "unique_8bit_bins": {
            "naive": bins_naive,
            "percentile": bins_pct,
            "log_gamma_toned": bins_toned,
        },
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch04 Step 01: 16-bit HDR Tone Mapping", run_step())
