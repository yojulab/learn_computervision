# Chapter 05 - L1 기초 (`L1_intro`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch05_dataset_format_eda.md](../../../docs/ch05_dataset_format_eda.md)

세 가지 표준 객체 검출 포맷의 바운딩박스 표현 차이를 직접 파싱하고 `batch_parts/part_01.png` 위에 오버레이합니다.

## 좌표 변환 관계

```mermaid
flowchart LR
    V["VOC XML (xmin, ymin, xmax, ymax)"] --> P["공통 xyxy 픽셀 좌표"]
    C["COCO JSON (x, y, w, h)"] --> P
    Y["YOLO TXT (cx, cy, w, h 정규화)"] --> P
```

## 스크립트 목록

| 파일 | 입력 파일 | 주요 출력 |
| :--- | :--- | :--- |
| [01_voc_xml_parse.py](./01_voc_xml_parse.py) | `annotations/voc/part_01.xml` | `output/ch05/l1_01_voc/voc_parsed_overlay.png` |
| [02_coco_json_explore.py](./02_coco_json_explore.py) | `annotations/coco_instances.json` | `output/ch05/l1_02_coco/coco_part01_overlay.png` |
| [03_yolo_txt_format.py](./03_yolo_txt_format.py) | `annotations/yolo/part_01.txt` | `output/ch05/l1_03_yolo/yolo_part01_overlay.png` |

## 실행 방법

```bash
python3 chapters/ch05_dataset_format_eda/L1_intro/01_voc_xml_parse.py
python3 chapters/ch05_dataset_format_eda/L1_intro/02_coco_json_explore.py
python3 chapters/ch05_dataset_format_eda/L1_intro/03_yolo_txt_format.py
```
