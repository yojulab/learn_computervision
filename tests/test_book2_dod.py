"""Book 2 (learn_cv_preprocessing) Definition of Done (DoD) 자동 검증 테스트."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2

REPO_ROOT = Path(__file__).resolve().parent.parent
CHAPTERS_DIR = REPO_ROOT / "chapters"
DOCS_DIR = REPO_ROOT / "docs"
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
MERMAID_BLOCK_RE = re.compile(r"```mermaid\s*(.*?)```", re.DOTALL)


def test_generate_samples_outputs() -> None:
    """data/generate_samples.py가 이미지·동영상·VOC/COCO/YOLO 샘플을 정상 생성하는지 검증합니다."""
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "data" / "generate_samples.py")],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"generate_samples failed:\n{proc.stderr}"

    samples = REPO_ROOT / "data" / "samples"
    assert (samples / "part_lowlight.png").exists()
    assert (samples / "tilted_gauge.png").exists()
    assert (samples / "gauge_corners.json").exists()
    assert (samples / "roi_targets.json").exists()

    cap = cv2.VideoCapture(str(samples / "conveyor_3s.mp4"))
    assert cap.isOpened()
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    assert frame_count >= 30

    ET.parse(samples / "annotations" / "voc" / "part_01.xml")
    coco = json.loads((samples / "annotations" / "coco_instances.json").read_text(encoding="utf-8"))
    assert {"images", "annotations", "categories"}.issubset(coco.keys())
    assert (samples / "annotations" / "yolo" / "part_01.txt").exists()


def test_zero_gui_blocking_calls() -> None:
    """헤드리스 보장을 위해 shared/, data/, chapters/ 내 GUI 블로킹 호출이 0건인지 검증합니다."""
    hits: list[str] = []
    for root in (REPO_ROOT / "shared", REPO_ROOT / "data", CHAPTERS_DIR):
        for p in sorted(root.rglob("*")):
            if p.suffix not in (".py", ".ipynb"):
                continue
            text = p.read_text(encoding="utf-8")
            for forbidden in ("cv2.imshow(", "cv2.waitKey("):
                if forbidden in text:
                    hits.append(f"{p.relative_to(REPO_ROOT)} contains {forbidden}")
    assert not hits, "GUI blocking calls found:\n" + "\n".join(hits)


def test_l1_intro_notebooks_one_to_one() -> None:
    """모든 L1_intro/*.py에 대응하는 .ipynb가 1:1 존재하고 L2/L3에는 .ipynb가 없어야 합니다."""
    l1_scripts = sorted(CHAPTERS_DIR.glob("ch*/L1_intro/*.py"))
    assert len(l1_scripts) == 19, f"Expected 19 L1_intro scripts, found {len(l1_scripts)}"
    for py_path in l1_scripts:
        assert py_path.with_suffix(".ipynb").exists(), f"Missing Jupytext notebook: {py_path}"

    for level in ("L2_practice", "L3_advanced"):
        unexpected = list(CHAPTERS_DIR.glob(f"ch*/{level}/*.ipynb"))
        assert not unexpected, f"Unexpected notebooks inside {level}: {unexpected}"


def test_all_chapter_and_subchapter_readmes_have_diagrams_and_tables() -> None:
    """허브·모든 챕터·모든 하위 챕터 README가 Mermaid 다이어그램과 표를 포함하는지 검증합니다."""
    required_readmes = [
        REPO_ROOT / "README.md",
        CHAPTERS_DIR / "README.md",
        DOCS_DIR / "README.md",
        REPO_ROOT / "shared" / "README.md",
        REPO_ROOT / "data" / "README.md",
        REPO_ROOT / "etc" / "README.md",
    ]
    for ch_dir in sorted(CHAPTERS_DIR.glob("ch*")):
        if not ch_dir.is_dir():
            continue
        required_readmes.append(ch_dir / "README.md")
        for sub_dir in sorted(ch_dir.iterdir()):
            if sub_dir.is_dir() and sub_dir.name.startswith("L"):
                required_readmes.append(sub_dir / "README.md")

    errors: list[str] = []
    for path in required_readmes:
        if not path.exists():
            errors.append(f"MISSING: {path.relative_to(REPO_ROOT)}")
            continue
        text = path.read_text(encoding="utf-8")
        blocks = MERMAID_BLOCK_RE.findall(text)
        if not blocks:
            errors.append(f"NO MERMAID: {path.relative_to(REPO_ROOT)}")
        for blk in blocks:
            if "<br" in blk.lower() or "<b>" in blk.lower():
                errors.append(f"HTML IN MERMAID: {path.relative_to(REPO_ROOT)}")
        if "| :---" not in text and "| :---:" not in text and "|---" not in text:
            errors.append(f"NO TABLE: {path.relative_to(REPO_ROOT)}")

    assert not errors, "README diagram/table check failed:\n" + "\n".join(errors)


def test_docs_and_readme_no_broken_relative_links() -> None:
    """핵심 Markdown 문서 내 깨진 내부 상대 경로 링크가 0건인지 검증합니다."""
    md_files = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "data" / "README.md",
        REPO_ROOT / "etc" / "README.md",
        REPO_ROOT / "shared" / "README.md",
        *sorted(DOCS_DIR.glob("*.md")),
        *sorted(CHAPTERS_DIR.rglob("*.md")),
    ]
    md_files = [p for p in md_files if p.exists()]
    broken: list[str] = []
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        for match in LINK_RE.finditer(text):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_no_anchor = target.split("#", 1)[0]
            if not target_no_anchor:
                continue
            if not (md_path.parent / target_no_anchor).resolve().exists():
                broken.append(f"{md_path.relative_to(REPO_ROOT)} -> {target}")

    assert not broken, "Broken relative links found:\n" + "\n".join(broken)


def test_all_chapter_scripts_execute_cleanly() -> None:
    """모든 L1_intro / L2_practice / L3_advanced 스크립트가 Exit Code 0으로 실행되는지 검증합니다."""
    scripts = sorted(CHAPTERS_DIR.glob("ch*/L*/*.py"))
    assert len(scripts) >= 31, f"Expected >=31 chapter scripts, found {len(scripts)}"
    for script in scripts:
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=90,
        )
        assert proc.returncode == 0, (
            f"Script failed: {script}\nSTDERR:\n{proc.stderr}\nSTDOUT:\n{proc.stdout}"
        )
