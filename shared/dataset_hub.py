"""Deterministic industrial vision lecture dataset generator and loader.

Generates reproducible real files under ``data/`` so every chapter reads from
actual disk assets (8-bit RGB PNG, 16-bit HDR PNG, Pascal VOC XML, COCO JSON,
YOLO TXT, JSONL auto-label candidates, and a WebDataset-format .tar shard).
"""

from __future__ import annotations

import io
import json
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
RAW_8BIT_DIR = DATA_DIR / "raw_8bit"
RAW_16BIT_DIR = DATA_DIR / "raw_16bit"
ANNOT_DIR = DATA_DIR / "annotations"
YOLO_DIR = ANNOT_DIR / "yolo_labels"
SHARD_DIR = DATA_DIR / "shards"


def _project_points(h: np.ndarray, pts: np.ndarray) -> np.ndarray:
    hom = np.column_stack([pts, np.ones(len(pts), dtype=np.float64)]) @ h.T
    denom = np.where(np.abs(hom[:, 2:3]) < 1e-8, 1e-8, hom[:, 2:3])
    return hom[:, :2] / denom


def _dlt_homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    rows = []
    for (x, y), (u, v) in zip(src, dst):
        rows.append([-x, -y, -1.0, 0.0, 0.0, 0.0, u * x, u * y, u])
        rows.append([0.0, 0.0, 0.0, -x, -y, -1.0, v * x, v * y, v])
    a = np.asarray(rows, dtype=np.float64)
    _, _, vt = np.linalg.svd(a)
    h = vt[-1].reshape(3, 3)
    return h / (h[2, 2] if abs(h[2, 2]) > 1e-12 else 1.0)


def _warp_rgb(img: np.ndarray, h_src_to_dst: np.ndarray, out_hw: tuple[int, int]) -> np.ndarray:
    oh, ow = out_hw
    h_inv = np.linalg.inv(h_src_to_dst)
    yy, xx = np.mgrid[0:oh, 0:ow]
    coords = np.stack([xx.ravel(), yy.ravel(), np.ones(oh * ow)], axis=0)
    src = h_inv @ coords
    sx = (src[0] / np.where(np.abs(src[2]) < 1e-8, 1e-8, src[2])).reshape(oh, ow)
    sy = (src[1] / np.where(np.abs(src[2]) < 1e-8, 1e-8, src[2])).reshape(oh, ow)
    out = np.zeros((oh, ow, img.shape[2]), dtype=np.float32)
    for c in range(img.shape[2]):
        out[..., c] = map_coordinates(img[..., c], [sy, sx], order=1, mode="constant", cval=18.0)
    return np.clip(out, 0, 255).astype(np.uint8)


def _build_pcb_uneven_light(rng: np.random.Generator) -> np.ndarray:
    """128x128 RGB PCB sample with lighting gradient, solder pads, Gaussian & S&P noise."""
    h, w = 128, 128
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lighting = 0.42 + 0.58 * (xx / (w - 1))
    img = np.zeros((h, w, 3), dtype=np.float32)
    # Dark green PCB substrate
    img[..., 0] = 32.0 * lighting
    img[..., 1] = 88.0 * lighting
    img[..., 2] = 56.0 * lighting

    # Horizontal copper traces
    for ry in (30, 64, 96):
        img[ry - 2 : ry + 2, 12:116] = np.array([150.0, 175.0, 110.0]) * lighting[ry - 2 : ry + 2, 12:116, None]

    # Rectangular IC pad
    img[42:86, 42:86] = np.array([215.0, 175.0, 92.0]) * lighting[42:86, 42:86, None]
    # Inner chip body (contrast region for color/threshold testing)
    img[52:76, 52:76] = np.array([58.0, 62.0, 72.0]) * lighting[52:76, 52:76, None]

    # Circular solder pads
    for cy, cx, rad in [(24, 28, 9), (24, 98, 10), (102, 34, 9), (102, 96, 10)]:
        mask = (yy - cy) ** 2 + (xx - cx) ** 2 <= rad**2
        img[mask] = np.array([232.0, 188.0, 105.0]) * lighting[mask, None]

    # Gaussian noise + sparse salt-and-pepper noise
    img += rng.normal(0.0, 9.0, size=img.shape).astype(np.float32)
    sp = rng.random((h, w))
    img[sp < 0.012] = 0.0
    img[sp > 0.988] = 255.0
    return np.clip(img, 0, 255).astype(np.uint8)


def _build_defect_plate(rng: np.random.Generator) -> np.ndarray:
    """128x128 metal inspection plate with polygon part, fine scratch, and pinholes."""
    h, w = 128, 128
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = 52.0 + 18.0 * np.sin(xx / 24.0)
    img = np.stack([base, base + 4.0, base + 8.0], axis=-1)

    # Bright square part contour in center
    part = (yy >= 24) & (yy < 104) & (xx >= 24) & (xx < 104)
    img[part] = [188.0, 192.0, 198.0]
    # Secondary small component
    sub = (yy >= 40) & (yy < 64) & (xx >= 42) & (xx < 68)
    img[sub] = [110.0, 125.0, 150.0]

    # Diagonal fine scratch defect
    scratch = (np.abs((yy - 30.0) - 0.85 * (xx - 60.0)) < 1.3) & (xx >= 62) & (xx <= 98) & (yy >= 30) & (yy <= 95)
    img[scratch] = [245.0, 75.0, 75.0]

    # Small pinholes inside bright part and stray bright specks in background
    for py, px in [(82, 48), (83, 48), (82, 49), (74, 80)]:
        img[py, px] = [20.0, 20.0, 20.0]
    for sy, sx in [(10, 12), (14, 110), (116, 18), (114, 112)]:
        img[sy, sx] = [250.0, 250.0, 250.0]

    img += rng.normal(0.0, 4.5, size=img.shape).astype(np.float32)
    return np.clip(img, 0, 255).astype(np.uint8)


def _build_tilted_nameplate(rng: np.random.Generator) -> tuple[np.ndarray, dict[str, Any]]:
    """128x160 tilted equipment nameplate with known corner coordinates."""
    src_h, src_w = 128, 160
    plate = np.full((src_h, src_w, 3), 26, dtype=np.float32)
    plate[16:112, 18:142] = [218, 224, 232]
    plate[22:106, 24:136] = [42, 68, 112]
    # Inner stripe bars representing label text lines
    for ry, x1 in [(38, 122), (56, 108), (74, 126), (90, 96)]:
        plate[ry : ry + 7, 36:x1] = [235, 210, 110]
    # Corner registration squares
    for cy, cx in [(26, 28), (26, 124), (94, 28), (94, 124)]:
        plate[cy : cy + 8, cx : cx + 8] = [240, 240, 240]

    src_corners = np.array([[18, 16], [142, 16], [142, 112], [18, 112]], dtype=np.float64)
    dst_corners = np.array([[30, 24], [134, 12], [144, 106], [18, 116]], dtype=np.float64)
    h_mat = _dlt_homography(src_corners, dst_corners)
    warped = _warp_rgb(plate, h_mat, (src_h, src_w)).astype(np.float32)
    warped += rng.normal(0.0, 2.5, size=warped.shape).astype(np.float32)
    meta = {
        "image": "data/raw_8bit/tilted_nameplate.png",
        "size_hw": [src_h, src_w],
        "src_front_corners_xy": src_corners.tolist(),
        "dst_tilted_corners_xy": dst_corners.tolist(),
        "homography_front_to_tilted": np.round(h_mat, 8).tolist(),
    }
    return np.clip(warped, 0, 255).astype(np.uint8), meta


def _build_hdr_16bit(rng: np.random.Generator) -> np.ndarray:
    """96x128 16-bit grayscale HDR sensor image with dark structure & specular spikes."""
    h, w = 96, 128
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Low-contrast dark industrial scene (values mostly 1200..9000)
    scene = 1800.0 + 3000.0 * (xx / (w - 1))
    rect = (yy >= 22) & (yy < 74) & (xx >= 26) & (xx < 102)
    scene[rect] += 3600.0
    ring = np.abs(np.hypot(yy - 48.0, xx - 64.0) - 16.0) < 3.0
    scene[ring] += 4200.0
    # Extreme specular hot pixels near uint16 ceiling
    scene[10, 12] = 64800.0
    scene[11, 12] = 63500.0
    scene[84, 118] = 65200.0
    scene += rng.normal(0.0, 260.0, size=scene.shape).astype(np.float32)
    return np.clip(scene, 0, 65535).astype(np.uint16)


def _write_voc_xml(path: Path) -> None:
    root = ET.Element("annotation")
    ET.SubElement(root, "folder").text = "raw_8bit"
    ET.SubElement(root, "filename").text = "pcb_uneven_light.png"
    size_el = ET.SubElement(root, "size")
    ET.SubElement(size_el, "width").text = "128"
    ET.SubElement(size_el, "height").text = "128"
    ET.SubElement(size_el, "depth").text = "3"

    objects = [
        ("ic_chip", (42, 42, 86, 86)),
        ("solder_pad", (19, 15, 37, 33)),
        ("solder_pad", (88, 14, 108, 34)),
        ("solder_pad", (25, 93, 43, 111)),
        ("solder_pad", (86, 92, 106, 112)),
    ]
    for name, (x1, y1, x2, y2) in objects:
        obj = ET.SubElement(root, "object")
        ET.SubElement(obj, "name").text = name
        ET.SubElement(obj, "difficult").text = "0"
        bbox = ET.SubElement(obj, "bndbox")
        ET.SubElement(bbox, "xmin").text = str(x1)
        ET.SubElement(bbox, "ymin").text = str(y1)
        ET.SubElement(bbox, "xmax").text = str(x2)
        ET.SubElement(bbox, "ymax").text = str(y2)

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(path, encoding="utf-8", xml_declaration=True)


def _write_coco_json(path: Path) -> None:
    categories = [
        {"id": 1, "name": "normal"},
        {"id": 2, "name": "scratch"},
        {"id": 3, "name": "crack"},
    ]
    images = [
        {"id": i, "file_name": f"sample_{i:02d}.png", "width": 128, "height": 128}
        for i in range(1, 21)
    ]
    # Intentionally imbalanced distribution: normal=14, scratch=4, crack=2 (ratio 7.0)
    class_seq = [1] * 14 + [2] * 4 + [3] * 2
    annotations = []
    for idx, cat_id in enumerate(class_seq, start=1):
        x = 16 + (idx * 7) % 64
        y = 18 + (idx * 11) % 60
        w = 24
        h = 20
        annotations.append(
            {
                "id": idx,
                "image_id": idx,
                "category_id": cat_id,
                "bbox": [x, y, w, h],
                "area": float(w * h),
                "iscrowd": 0,
                "segmentation": [[x, y, x + w, y, x + w, y + h, x, y + h]],
            }
        )
    payload = {"categories": categories, "images": images, "annotations": annotations}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _write_yolo_labels() -> None:
    YOLO_DIR.mkdir(parents=True, exist_ok=True)
    # 3 valid normalized YOLO files: class cx cy w h
    (YOLO_DIR / "sample_00.txt").write_text("0 0.50 0.50 0.34 0.34\n1 0.22 0.19 0.14 0.14\n", encoding="utf-8")
    (YOLO_DIR / "sample_01.txt").write_text("1 0.77 0.19 0.16 0.16\n2 0.30 0.78 0.15 0.15\n", encoding="utf-8")
    (YOLO_DIR / "sample_02.txt").write_text("0 0.50 0.48 0.30 0.32\n", encoding="utf-8")
    # 1 intentionally corrupted label file for validation testing
    (YOLO_DIR / "sample_03_corrupt.txt").write_text(
        "0 1.25 0.50 0.30 0.30\n"   # cx > 1.0
        "1 0.40 0.40 -0.10 0.20\n"  # negative width
        "9 0.50 0.50 0.20 0.20\n",  # undefined class id
        encoding="utf-8",
    )


def _write_auto_label_jsonl(path: Path, rng: np.random.Generator) -> None:
    """24 VLM auto-label candidates with 3 near-duplicate pairs and 2 strong outliers."""
    base = rng.normal(0.0, 0.14, size=(24, 16))
    base[:, 0] += 1.0
    # 3 near-duplicate pairs
    base[1] = base[0] + rng.normal(0.0, 0.002, size=16)
    base[5] = base[4] + rng.normal(0.0, 0.002, size=16)
    base[9] = base[8] + rng.normal(0.0, 0.002, size=16)
    # 2 strong outliers
    base[22] = -base[0] * 3.2
    base[23] = np.array([(-1.0) ** k * 2.5 for k in range(16)])

    logits = rng.normal(0.0, 2.0, size=(24, 3))
    logits[:8, 0] += 4.5
    logits[18:22] = np.array([0.1, 0.0, -0.1])
    exp_l = np.exp(logits - logits.max(axis=1, keepdims=True))
    probs = exp_l / exp_l.sum(axis=1, keepdims=True)

    lines = []
    for i in range(24):
        rec = {
            "sample_id": f"auto_{i:03d}",
            "probs": [round(float(v), 5) for v in probs[i]],
            "embedding": [round(float(v), 5) for v in base[i]],
        }
        lines.append(json.dumps(rec, ensure_ascii=False))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_webdataset_shard(path: Path, rng: np.random.Generator, count: int = 8) -> None:
    """Write a standard WebDataset-style .tar shard containing png, cls, and json members."""
    labels = ["normal", "scratch", "crack"]
    with tarfile.open(path, "w") as tf:
        for i in range(count):
            key = f"{i:06d}"
            cls_id = i % len(labels)
            arr = rng.integers(30, 220, size=(32, 32, 3), dtype=np.uint8)
            arr[8:24, 8:24, cls_id] = 240
            buf = io.BytesIO()
            Image.fromarray(arr).save(buf, format="PNG")
            png_bytes = buf.getvalue()

            cls_bytes = str(cls_id).encode("utf-8")
            meta_bytes = json.dumps(
                {"key": key, "label": labels[cls_id], "cls_id": cls_id, "shape": [32, 32, 3]},
                ensure_ascii=False,
            ).encode("utf-8")

            for ext, payload in (("png", png_bytes), ("cls", cls_bytes), ("json", meta_bytes)):
                info = tarfile.TarInfo(name=f"{key}.{ext}")
                info.size = len(payload)
                tf.addfile(info, io.BytesIO(payload))


def ensure_lecture_dataset(force: bool = False, seed: int = 42) -> dict[str, str]:
    """Ensure all Part 2-1 lecture dataset files exist on disk; generate if missing."""
    required = [
        RAW_8BIT_DIR / "pcb_uneven_light.png",
        RAW_8BIT_DIR / "defect_plate.png",
        RAW_8BIT_DIR / "tilted_nameplate.png",
        RAW_16BIT_DIR / "industrial_hdr_16bit.png",
        ANNOT_DIR / "nameplate_corners.json",
        ANNOT_DIR / "voc_sample.xml",
        ANNOT_DIR / "coco_instances.json",
        YOLO_DIR / "sample_03_corrupt.txt",
        ANNOT_DIR / "auto_label_candidates.jsonl",
        SHARD_DIR / "industrial_shard_000.tar",
    ]
    if not force and all(p.exists() for p in required):
        return {p.name: str(p.relative_to(REPO_ROOT)) for p in required}

    for d in (RAW_8BIT_DIR, RAW_16BIT_DIR, ANNOT_DIR, YOLO_DIR, SHARD_DIR):
        d.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(seed)
    Image.fromarray(_build_pcb_uneven_light(rng)).save(RAW_8BIT_DIR / "pcb_uneven_light.png")
    Image.fromarray(_build_defect_plate(rng)).save(RAW_8BIT_DIR / "defect_plate.png")
    tilted_img, tilted_meta = _build_tilted_nameplate(rng)
    Image.fromarray(tilted_img).save(RAW_8BIT_DIR / "tilted_nameplate.png")
    (ANNOT_DIR / "nameplate_corners.json").write_text(
        json.dumps(tilted_meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    hdr16 = _build_hdr_16bit(rng)
    Image.fromarray(hdr16).save(RAW_16BIT_DIR / "industrial_hdr_16bit.png")

    _write_voc_xml(ANNOT_DIR / "voc_sample.xml")
    _write_coco_json(ANNOT_DIR / "coco_instances.json")
    _write_yolo_labels()
    _write_auto_label_jsonl(ANNOT_DIR / "auto_label_candidates.jsonl", rng)
    _write_webdataset_shard(SHARD_DIR / "industrial_shard_000.tar", rng, count=8)

    return {p.name: str(p.relative_to(REPO_ROOT)) for p in required}


def load_rgb_image(rel_path: str | Path) -> np.ndarray:
    ensure_lecture_dataset()
    p = Path(rel_path)
    if not p.is_absolute():
        p = REPO_ROOT / p
    return np.asarray(Image.open(p).convert("RGB"), dtype=np.uint8)


def load_hdr_16bit_image(rel_path: str | Path = "data/raw_16bit/industrial_hdr_16bit.png") -> np.ndarray:
    ensure_lecture_dataset()
    p = Path(rel_path)
    if not p.is_absolute():
        p = REPO_ROOT / p
    arr = np.asarray(Image.open(p))
    if arr.dtype != np.uint16:
        arr = arr.astype(np.uint16)
    return arr


def load_json(rel_path: str | Path) -> dict[str, Any]:
    ensure_lecture_dataset()
    p = Path(rel_path)
    if not p.is_absolute():
        p = REPO_ROOT / p
    return json.loads(p.read_text(encoding="utf-8"))


def load_jsonl(rel_path: str | Path) -> list[dict[str, Any]]:
    ensure_lecture_dataset()
    p = Path(rel_path)
    if not p.is_absolute():
        p = REPO_ROOT / p
    rows = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


if __name__ == "__main__":
    manifest = ensure_lecture_dataset(force=True)
    hdr = load_hdr_16bit_image()
    print(json.dumps({
        "generated_count": len(manifest),
        "hdr16_dtype": str(hdr.dtype),
        "hdr16_range": [int(hdr.min()), int(hdr.max())],
        "files": manifest,
    }, ensure_ascii=False, indent=2))
