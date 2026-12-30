# ch03. 고전 데이터 증강, LabelImg VOC ROI 크롭 및 클래스 불균형 리샘플링

## 1. 단원 학습 목표 & 아키텍처 위치

- 고전 이미지 증강(**Flip · Rotate · Crop · ColorJitter · Salt & Pepper · Blur**) 파이프라인을 실제 PCB 영상에 적용합니다.
- LabelImg 표준 **Pascal VOC XML(`data/annotations/voc_sample.xml`)** 을 파싱해 객체별 ROI 패치를 안전하게 크롭합니다.
- `data/annotations/coco_instances.json`의 **불균형 분포(14:4:2, Imbalance Ratio 7.0)** 를 진단하고 오버샘플링·언더샘플링·역빈도 클래스 가중치를 계산합니다.

| 트랙 구분 | 위치 | 대응 세션 | 핵심 기술 |
| :--- | :--- | :--- | :--- |
| **Stage A · 고전 기반** | `chapters/ch03_classic_augmentation_labeling_balance/` | A6 | Flip/Rotate/Crop/Jitter, Pascal VOC XML, 클래스 불균형 리샘플링 |

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    PCB["pcb_uneven_light.png"] --> AUG["Flip / Rotate / Jitter / Noise"]
    VOC["voc_sample.xml (LabelImg)"] --> ROI["ROI 크롭 및 클리핑"]
    COCO["coco_instances.json (14:4:2)"] --> BAL["불균형 진단 / 오버·언더 샘플링"]
    ROI --> OUT["data/outputs/ch03_classic_aug_roi.png"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch03_classic_augmentation_labeling_balance/
├── __init__.py
├── README.md
├── 01_beginner.py      # 고전 증강 + VOC XML 파싱 및 ROI 크롭
├── 02_expert.py        # 불균형 지표·오버/언더 샘플링·가중치 및 비교 PNG
├── lab_minimal.ipynb   # 입문/심화 결과 비교 최소 노트북 (4셀)
└── test_ch03.py        # pytest 자동 검증
```

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch03_classic_augmentation_labeling_balance/01_beginner.py
./run.sh exec app python chapters/ch03_classic_augmentation_labeling_balance/02_expert.py
./run.sh exec app pytest chapters/ch03_classic_augmentation_labeling_balance -v
```

### 로컬 실행 (`PYTHONPATH` 불필요)
```bash
python chapters/ch03_classic_augmentation_labeling_balance/01_beginner.py
python chapters/ch03_classic_augmentation_labeling_balance/02_expert.py
pytest chapters/ch03_classic_augmentation_labeling_balance -v
```

### AI CLI 추천 프롬프트
1. `coco_instances.json`의 불균형 데이터에서 오버샘플링과 클래스 가중치(`class_weights`)의 장단점을 비교해줘.
2. `parse_voc_and_crop_rois`에 이미지 경계를 벗어난 음수 좌표 XML이 입력될 때 어떻게 클리핑되는지 설명해줘.
3. 고전 수작업 라벨링·리샘플링이 수십만 장 규모에서 갖는 한계를 정리하고 Stage B(`ch06`)와 비교해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [ ] `voc_sample.xml`의 5개 객체(`ic_chip` 1개, `solder_pad` 4개)를 모두 유효 ROI로 크롭했는가?
- [ ] `Imbalance Ratio = 7.0`에서 역빈도 가중치가 `crack > scratch > normal` 순으로 산출됨을 확인했는가?
- [ ] `data/outputs/ch03_classic_aug_roi.png`에서 증강 결과와 크롭된 ROI가 정상 렌더링되는가?

> **💡 실무 팁 (Production Tip):** 소수 결함 클래스를 단순 복제 오버샘플링하면 과적합 위험이 크므로, 반드시 Flip·ColorJitter·미세 회전 같은 증강과 결합하거나 역빈도 손실 가중치를 함께 사용해야 합니다.
