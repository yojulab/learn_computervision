# ch05. 파운데이션 ROI(SAM 스타일), 심층 특징 매칭(LightGlue) 및 Letterbox

## 1. 단원 학습 목표 & 아키텍처 위치

- 고전 임계 ROI와 **SAM 스타일 양성/음성 포인트 + 박스 프롬프트 마스크 디코딩**을 목표 결함 IoU로 비교합니다.
- **SuperPoint/LightGlue 스타일 어텐션 컨텍스트 강화 + 로그 Sinkhorn 최적 수송(Dustbin 기각 포함)** 으로 비매칭 이상치를 제거해 정밀도(Precision)를 높입니다.
- 다중 해상도 입력에 대해 종횡비를 보존하는 **`LetterboxTransform`** 및 바운딩박스 역변환 무손실 복원을 검증합니다.

| 트랙 구분 | 위치 | 대응 세션 | 핵심 기술 |
| :--- | :--- | :--- | :--- |
| **Stage B · 최신 실무** | `chapters/ch08_modern_foundation_roi_deepmatch_letterbox/` | B3 · B4 | SAM 프롬프트 ROI, LightGlue Sinkhorn 매칭, Letterbox 역변환 |

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    DEF["defect_plate.png"] --> SAM["양성/음성 포인트 + 박스 프롬프트 ROI"]
    DESC["Keypoint 디스크립터 (+이상치)"] --> LG["Attention + Log-Sinkhorn (Dustbin)"]
    TILT["tilted_nameplate.png"] --> LB["LetterboxTransform (순/역변환)"]
    SAM --> OUT["data/outputs/ch05_sam_lightglue_letterbox.png"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch08_modern_foundation_roi_deepmatch_letterbox/
├── __init__.py
├── README.md
├── 01_beginner.py                      # 시드 포인트 마스크 + Letterbox 좌표 왕복 복원
├── 02_expert.py                        # SAM 프롬프트 비교·LightGlue Sinkhorn·비교 PNG
├── step01_sam_prompt_roi_mask.py       # [단독 실습] SAM 양성/음성/박스 프롬프트 ROI vs 임계값 IoU
├── step02_lightglue_sinkhorn_matching.py# [단독 실습] 교차 어텐션 + 로그-Sinkhorn Dustbin 매칭
├── step03_letterbox_aspect_resize.py   # [단독 실습] 비정방형 영상 종횡비 보존 Letterbox 패딩
├── step04_letterbox_box_roundtrip.py   # [단독 실습] Letterbox 박스 순/역변환 왕복 오차 0.0 검증
├── lab_minimal.ipynb                   # 입문/심화 결과 비교 최소 노트북 (4셀)
└── test_ch05.py                        # pytest 자동 검증
```

### 기능별 단독 실습 파일 (`step01` ~ `step04`)

| 단계 | 파일명 | 핵심 학습 내용 | 직접 실행 명령어 |
| :---: | :--- | :--- | :--- |
| `step01` | `step01_sam_prompt_roi_mask.py` | 양성/음성 포인트 + 박스 프롬프트 SAM ROI 마스크 vs 단일 임계값 IoU 비교 | `python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step01_sam_prompt_roi_mask.py` |
| `step02` | `step02_lightglue_sinkhorn_matching.py` | 교차 어텐션 + Dustbin 로그-Sinkhorn 이중 확률 매칭 vs Greedy NN 정밀도 비교 | `python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step02_lightglue_sinkhorn_matching.py` |
| `step03` | `step03_letterbox_aspect_resize.py` | 비정방형(`128x160`) 영상의 종횡비 보존 스케일링 및 대칭 회색(`114`) 패딩 삽입 | `python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step03_letterbox_aspect_resize.py` |
| `step04` | `step04_letterbox_box_roundtrip.py` | `forward_box` → `inverse_box` 왕복 변환 오차(`0.0`) 및 패딩 누락 오차 대조 | `python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step04_letterbox_box_roundtrip.py` |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/01_beginner.py
./run.sh exec app python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/02_expert.py
./run.sh exec app python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step01_sam_prompt_roi_mask.py
./run.sh exec app pytest chapters/ch08_modern_foundation_roi_deepmatch_letterbox -v
```

### 로컬 실행 (`PYTHONPATH` 불필요)
```bash
python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/01_beginner.py
python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/02_expert.py
python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step01_sam_prompt_roi_mask.py
python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step02_lightglue_sinkhorn_matching.py
python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step03_letterbox_aspect_resize.py
python chapters/ch08_modern_foundation_roi_deepmatch_letterbox/step04_letterbox_box_roundtrip.py
pytest chapters/ch08_modern_foundation_roi_deepmatch_letterbox -v
```

### AI CLI 추천 프롬프트
1. `sam_prompt_vs_contour_roi`에서 음성 포인트를 제거했을 때 `sam_prompt_roi_iou`가 어떻게 변하는지 확인해줘.
2. `lightglue_sinkhorn_match`의 `dustbin_score`를 높일 때 정밀도(Precision)와 재현율(Recall) 트레이드오프를 설명해줘.
3. 검출 모델 추론 후 원본 해상도로 좌표를 복원할 때 Letterbox 패딩 오프셋을 빼야 하는 이유를 정리해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [ ] 양성/음성 포인트 프롬프트가 하위 부품 영역을 정교하게 배제하는지 확인했는가?
- [ ] Dustbin이 포함된 Sinkhorn 매칭이 고전 NN 대비 `matching_precision`을 높임을 확인했는가?
- [ ] `bbox_roundtrip_err < 1e-4`로 순/역변환이 무손실임을 확인했는가?

> **💡 실무 팁 (Production Tip):** 검출 모델이 `640x640` 정사각형 입력을 요구할 때 단순 강제 리사이즈(Stretch)를 하면 종횡비가 왜곡돼 소형 결함 검출률이 떨어지므로 반드시 Letterbox와 역변환 메타데이터를 함께 보관하세요.
