"""이미지 전처리 & 컴퓨터 비전 기초 (learn_cv_preprocessing) DoD 자동 검증 테스트."""

from __future__ import annotations

import json
import os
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
BOOK_TOKEN_RE = re.compile(r"\bbook\s*[_-]?\s*[0-9]+\b", re.IGNORECASE)
BOOK_FILE_RE = re.compile(r"book[0-9]", re.IGNORECASE)
DURATION_TOKENS = ("48시간", "6일", "08:00:00", "(0.5h)", "일일 과제")
TEXT_SUFFIXES = {
    ".py",
    ".md",
    ".html",
    ".js",
    ".css",
    ".yml",
    ".yaml",
    ".toml",
    ".txt",
    ".json",
    ".example",
    ".sh",
}


def _iter_repo_files() -> list[Path]:
    """아카이브·캐시·.git을 제외한 저장소 내 텍스트 파일을 열거합니다."""
    files: list[Path] = []
    skip_dirs = {".git", ".pytest_cache", "__pycache__", "output"}
    for root, dirs, filenames in os.walk(REPO_ROOT):
        rel_root = Path(root).relative_to(REPO_ROOT)
        dirs[:] = [
            d
            for d in dirs
            if d not in skip_dirs
            and not (rel_root == Path("etc") and d.startswith("legacy"))
            and not (rel_root == Path("data") and d == "samples")
        ]
        for fname in filenames:
            path = Path(root) / fname
            rel = path.relative_to(REPO_ROOT)
            if rel == Path("tests/test_dod.py"):
                continue
            files.append(path)
    return sorted(files)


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


def test_root_readme_standard_template() -> None:
    """루트 README.md가 표준 4개 섹션 제목과 2개 이상의 Mermaid 다이어그램을 포함하는지 검증합니다."""
    text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    required_headings = (
        "## 1. 전체 학습 아키텍처",
        "## 2. 표준 디렉터리 구조 및 허브 문서",
        "## 3. 챕터별 교안 및 실습 코드 맵",
        "## 4. 설치 및 실행 가이드",
    )
    for heading in required_headings:
        assert heading in text, f"Missing heading in README.md: {heading}"
    blocks = MERMAID_BLOCK_RE.findall(text)
    assert len(blocks) >= 2, f"Expected >= 2 Mermaid blocks in README.md, found {len(blocks)}"


def test_workflows_only_main_branch() -> None:
    """.github/workflows/*.yml에서 develop 브랜치 트리거가 제거되었는지 검증합니다."""
    workflow_files = sorted((REPO_ROOT / ".github" / "workflows").glob("*.yml"))
    assert workflow_files, "No workflow YAML files found"
    for wf in workflow_files:
        text = wf.read_text(encoding="utf-8")
        assert "develop" not in text, f"Forbidden 'develop' reference found in {wf}"


def test_zero_book_numbering_and_duration_tokens() -> None:
    """저장소 내 Book 번호 표기, book[0-9] 파일명, 교육 기간/일차 표기가 0건인지 검증합니다."""
    book_hits: list[str] = []
    name_hits: list[str] = []
    duration_hits: list[str] = []

    for path in _iter_repo_files():
        rel = path.relative_to(REPO_ROOT)
        if BOOK_FILE_RE.search(path.name):
            name_hits.append(str(rel))
        if path.suffix not in TEXT_SUFFIXES and path.name not in {"Dockerfile", ".env.example"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if BOOK_TOKEN_RE.search(text):
            book_hits.append(str(rel))
        for tok in DURATION_TOKENS:
            if tok in text:
                duration_hits.append(f"{rel} contains {tok!r}")

    assert not name_hits, "Files matching book[0-9]:\n" + "\n".join(name_hits)
    assert not book_hits, "Book numbering tokens found:\n" + "\n".join(book_hits)
    assert not duration_hits, "Duration/day tokens found:\n" + "\n".join(duration_hits)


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


def test_web_ppt_pages_and_code_links() -> None:
    """GitHub Pages 웹 PPT 파일, 금지 요소(카툰/연습문제) 0건, 내부·GitHub 링크 유효성을 검증합니다."""
    required_files = [
        DOCS_DIR / ".nojekyll",
        DOCS_DIR / "index.html",
        DOCS_DIR / "prologue.html",
        DOCS_DIR / "lecture.html",
        DOCS_DIR / "presenter.html",
        DOCS_DIR / "deck.css",
        DOCS_DIR / "engine.js",
        DOCS_DIR / "ui.js",
        DOCS_DIR / "slides" / "00_manifest.js",
        DOCS_DIR / "slides" / "p_prologue.js",
        DOCS_DIR / "slides" / "s0_opening.js",
        DOCS_DIR / "slides" / "s1_part1.js",
        DOCS_DIR / "slides" / "s2_part2.js",
        DOCS_DIR / "slides" / "s3_part3.js",
        DOCS_DIR / "slides" / "s4_closing.js",
        DOCS_DIR / "viz" / "ch01_image_color.html",
        DOCS_DIR / "viz" / "ch02_geometry_roi.html",
        DOCS_DIR / "viz" / "ch03_histogram_filter.html",
        DOCS_DIR / "viz" / "ch04_edge_contour_video.html",
        DOCS_DIR / "viz" / "ch05_dataset_format_eda.html",
        DOCS_DIR / "viz" / "ch06_augmentation_pipeline.html",
    ]
    missing = [str(p.relative_to(REPO_ROOT)) for p in required_files if not p.exists()]
    assert not missing, f"Missing Web PPT files: {missing}"

    index_html = (DOCS_DIR / "index.html").read_text(encoding="utf-8")
    home_sub_match = re.search(r'<p class="home-sub">(.*?)</p>', index_html, re.DOTALL)
    assert home_sub_match, "Missing .home-sub paragraph in docs/index.html"
    assert "Part 1" not in home_sub_match.group(1), "Part 1 summary line left in .home-sub"
    assert ">선수 지식<" in index_html, "Missing '>선수 지식<' label in docs/index.html"
    for banned_hero in ("초급자 선수 지식", "실행 환경", "실행 ("):
        assert banned_hero not in index_html, f"Banned hero text {banned_hero!r} in docs/index.html"

    slide_files = sorted((DOCS_DIR / "slides").glob("*.js"))
    for sf in [DOCS_DIR / "index.html", *slide_files]:
        txt = sf.read_text(encoding="utf-8")
        low = txt.lower()
        assert "cartoon" not in low and "카툰" not in txt, f"Cartoon ref found in {sf}"
        if sf.suffix == ".js":
            for banned in ("buildLabSlide", "실습 미션", "모범 답안", "모범답안"):
                assert banned not in txt, f"Forbidden exercise/lab marker {banned!r} in {sf}"

    # Validate GitHub blob/tree links point to existing repo paths
    gh_re = re.compile(
        r"https://github\.com/yojulab/learn_cv_preprocessing/(?:blob|tree)/main/([A-Za-z0-9_./-]+)"
    )
    js_path_re = re.compile(r"['\"]((?:chapters|docs|data|dockers)/[A-Za-z0-9_./-]+)['\"]")
    broken_gh: list[str] = []
    scan_files = [
        *sorted(DOCS_DIR.glob("*.html")),
        *sorted((DOCS_DIR / "viz").glob("*.html")),
        *slide_files,
    ]
    for f in scan_files:
        txt = f.read_text(encoding="utf-8")
        for m in gh_re.finditer(txt):
            rel = m.group(1).rstrip(".,);'\"")
            if not (REPO_ROOT / rel).exists():
                broken_gh.append(f"{f.relative_to(REPO_ROOT)} -> {rel}")
        if f.suffix == ".js":
            for m in js_path_re.finditer(txt):
                rel = m.group(1)
                if not (REPO_ROOT / rel).exists():
                    broken_gh.append(f"{f.relative_to(REPO_ROOT)} -> {rel}")
    assert not broken_gh, "Broken GitHub/repo paths in Web PPT:\n" + "\n".join(broken_gh)

    # Validate local href/src in docs/*.html
    attr_re = re.compile(r'(?:href|src)="([^"]+)"')
    broken_local: list[str] = []
    for html_file in sorted(DOCS_DIR.glob("*.html")):
        txt = html_file.read_text(encoding="utf-8")
        for m in attr_re.finditer(txt):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "data:", "mailto:", "#")):
                continue
            target_clean = target.split("#", 1)[0].split("?", 1)[0]
            if not target_clean:
                continue
            if not (html_file.parent / target_clean.split("?", 1)[0]).resolve().exists():
                broken_local.append(f"{html_file.relative_to(REPO_ROOT)} -> {target}")
    assert not broken_local, "Broken local links in docs/*.html:\n" + "\n".join(broken_local)

    # Ensure Web PPT & viz pages use pure SVG diagrams (zero Mermaid foreignObject clipping)
    for html_file in [*sorted(DOCS_DIR.glob("*.html")), *sorted((DOCS_DIR / "viz").glob("*.html"))]:
        txt = html_file.read_text(encoding="utf-8")
        assert 'pre class="mermaid"' not in txt, f"Legacy Mermaid block left in {html_file}"
        assert "<foreignObject" not in txt, f"foreignObject found in {html_file}"
        if html_file.parent.name == "viz":
            assert "<svg " in txt and "</svg>" in txt, f"Missing inline SVG diagram in {html_file}"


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
