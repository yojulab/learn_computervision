# Chapter 05 - L1 기초 (`L1_intro`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch05_dataset_format_eda.md](../../../docs/ch05_dataset_format_eda.md)

세 가지 표준 객체 검출 포맷의 바운딩박스 표현 차이를 직접 파싱하고 `batch_parts/part_01.png` 위에 오버레이합니다.

> **이 단계가 필요한 이유**: `Ch.04`까지의 규칙 기반 검출은 복잡 결함 일반화에 한계가 있어 딥러닝 탐지 모델로 넘어가야 합니다. 도구마다 다른 좌표 단위를 직접 파싱·시각화해 오프셋 실수를 예방합니다. (한계: 일괄 변환·불량 라벨 탐지 자동화는 `L2_practice`에서 해결합니다.)

## 좌표 변환 관계

```mermaid
flowchart LR
    V["VOC XML (xmin, ymin, xmax, ymax)"] --> P["공통 xyxy 픽셀 좌표"]
    C["COCO JSON (x, y, w, h)"] --> P
    Y["YOLO TXT (cx, cy, w, h 정규화)"] --> P
```

## 스크립트 목록

| 파일 | 입력 파일 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- |
| [01_voc_xml_parse.py](./01_voc_xml_parse.py) | `annotations/voc/part_01.xml` | 이미지별 XML 가독성 확인 (파일 수 폭증 시 관리·검색 비효율) |
| [02_coco_json_explore.py](./02_coco_json_explore.py) | `annotations/coco_instances.json` | 단일 JSON 3단 구조 탐색 (`category_id` 1-based 흔함 주의) |
| [03_yolo_txt_format.py](./03_yolo_txt_format.py) | `annotations/yolo/part_01.txt` | 리사이즈 불변 `[0,1]` 정규화 좌표 역변환 검증 (원본 해상도 정보 별도 관리 필요) |

## 실행 방법

```bash
python3 chapters/ch05_dataset_format_eda/L1_intro/01_voc_xml_parse.py
python3 chapters/ch05_dataset_format_eda/L1_intro/02_coco_json_explore.py
python3 chapters/ch05_dataset_format_eda/L1_intro/03_yolo_txt_format.py
```
