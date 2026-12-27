#!/usr/bin/env python3
"""
Extract page/slide-numbered text from PPTX, DOCX, PDF, Markdown, and TXT files.

PPTX, DOCX, MD, and TXT use only Python's standard library (zero extra deps).
PDF uses pymupdf (preferred) or pypdf if installed.

Usage:
  python3 scripts/extract_materials.py <course_dir> --out <output_dir>
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

SUPPORTED_EXTS = {".pptx", ".docx", ".pdf", ".md", ".txt"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".work", "study_suite", "output"}


def slugify(name: str) -> str:
    s = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", name).strip("_")
    return s[:80] or "material"


def _extract_paragraphs(root: ET.Element) -> list[str]:
    lines = []
    for p in root.iter():
        if p.tag.endswith("}p"):
            runs = [elem.text for elem in p.iter() if elem.tag.endswith("}t") and elem.text]
            line = "".join(runs).strip()
            if line:
                lines.append(line)
    return lines


def extract_pptx(path: Path) -> list[dict]:
    pages = []
    with zipfile.ZipFile(path, "r") as zf:
        slide_names = [
            n for n in zf.namelist()
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)
        ]
        slide_names.sort(key=lambda n: int(re.search(r"slide(\d+)\.xml$", n).group(1)))
        for idx, sname in enumerate(slide_names, 1):
            root = ET.fromstring(zf.read(sname))
            texts = _extract_paragraphs(root)
            # Also check speaker notes if present
            note_name = f"ppt/notesSlides/notesSlide{idx}.xml"
            notes = []
            if note_name in zf.namelist():
                nroot = ET.fromstring(zf.read(note_name))
                notes = [t for t in _extract_paragraphs(nroot) if not t.isdigit()]
            pages.append({
                "page": idx,
                "text": "\n".join(texts),
                "notes": "\n".join(notes),
            })
    return pages


def extract_docx(path: Path) -> list[dict]:
    with zipfile.ZipFile(path, "r") as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    body = next((el for el in root if el.tag.endswith("}body")), root)
    blocks = []
    for child in body:
        if child.tag.endswith("}p"):
            line = "".join(t.text for t in child.iter() if t.tag.endswith("}t") and t.text).strip()
            if line:
                blocks.append(line)
        elif child.tag.endswith("}tbl"):
            for tr in child:
                if not tr.tag.endswith("}tr"):
                    continue
                cells = []
                for tc in tr:
                    if not tc.tag.endswith("}tc"):
                        continue
                    cell_lines = _extract_paragraphs(tc)
                    cells.append(" / ".join(cell_lines))
                if any(cells):
                    blocks.append("| " + " | ".join(cells) + " |")
    # Chunk into ~2500-char logical sections for easy citation
    pages = []
    buf, size = [], 0
    for line in blocks:
        buf.append(line)
        size += len(line)
        if size >= 2500:
            pages.append({"page": len(pages) + 1, "text": "\n".join(buf)})
            buf, size = [], 0
    if buf:
        pages.append({"page": len(pages) + 1, "text": "\n".join(buf)})
    return pages


def extract_pdf(path: Path) -> list[dict]:
    try:
        import pymupdf  # type: ignore
        doc = pymupdf.open(path)
        pages = []
        for idx, page in enumerate(doc, 1):
            pages.append({"page": idx, "text": page.get_text("text").strip()})
        doc.close()
        return pages
    except ImportError:
        pass

    try:
        from pypdf import PdfReader  # type: ignore
        reader = PdfReader(str(path))
        return [
            {"page": idx, "text": (page.extract_text() or "").strip()}
            for idx, page in enumerate(reader.pages, 1)
        ]
    except ImportError:
        raise RuntimeError(
            f"Cannot extract PDF '{path.name}': install pymupdf or pypdf "
            "(pip install pymupdf)"
        )


def extract_text_file(path: Path) -> list[dict]:
    content = path.read_text(encoding="utf-8", errors="replace").strip()
    return [{"page": 1, "text": content}]


def detect_chapter_no(path: Path) -> int | None:
    text = f"{path.parent.name} {path.stem}"
    m = re.search(r"(?:第\s*0*(\d+)\s*章|chapter\s*0*(\d+)|ch\s*0*(\d+))", text, re.I)
    if m:
        return int(next(g for g in m.groups() if g is not None))
    return None


def scan_files(root: Path) -> list[Path]:
    if root.is_file():
        return [root] if root.suffix.lower() in SUPPORTED_EXTS else []
    found = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if any(part.startswith(".") or part in SKIP_DIRS for part in p.relative_to(root).parts[:-1]):
            continue
        if p.name.startswith(".") or p.name.startswith("~$"):
            continue
        if p.suffix.lower() in SUPPORTED_EXTS:
            found.append(p)
    return found


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract page-numbered course materials to JSON.")
    ap.add_argument("source", type=Path, help="Course directory or single file")
    ap.add_argument("--out", type=Path, required=True, help="Output directory for extracted JSON")
    args = ap.parse_args()

    src = args.source.resolve()
    out_dir = args.out.resolve()
    chapters_dir = out_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)

    files = scan_files(src)
    if not files:
        print(f"No supported files found in {src}", file=sys.stderr)
        sys.exit(1)

    manifest = {
        "source_root": str(src),
        "total_files": len(files),
        "files": [],
    }

    for idx, fpath in enumerate(files, 1):
        ext = fpath.suffix.lower()
        try:
            if ext == ".pptx":
                pages = extract_pptx(fpath)
            elif ext == ".docx":
                pages = extract_docx(fpath)
            elif ext == ".pdf":
                pages = extract_pdf(fpath)
            else:
                pages = extract_text_file(fpath)
        except Exception as exc:
            print(f"[WARN] Failed to extract {fpath}: {exc}", file=sys.stderr)
            continue

        slug = f"{idx:02d}_{slugify(fpath.stem)}"
        bundle_path = chapters_dir / f"{slug}.json"
        ch_no = detect_chapter_no(fpath)
        low_text_pages = [
            p["page"] for p in pages
            if len((p.get("text") or "").strip()) < 20 and len((p.get("notes") or "").strip()) < 20
        ]
        bundle = {
            "file": fpath.name,
            "relative_path": str(fpath.relative_to(src)) if src.is_dir() else fpath.name,
            "format": ext.lstrip("."),
            "detected_chapter": ch_no,
            "page_count": len(pages),
            "low_text_pages": low_text_pages,
            "pages": pages,
        }
        bundle_path.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")

        manifest["files"].append({
            "file": fpath.name,
            "relative_path": bundle["relative_path"],
            "format": bundle["format"],
            "detected_chapter": ch_no,
            "page_count": len(pages),
            "low_text_pages": low_text_pages,
            "bundle": f"chapters/{slug}.json",
        })
        low_note = f" (low-text/image pages: {len(low_text_pages)})" if low_text_pages else ""
        print(f"Extracted {fpath.name}: {len(pages)} pages{low_note} -> {bundle_path.name}")

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote manifest ({len(manifest['files'])} files) -> {manifest_path}")


if __name__ == "__main__":
    main()
