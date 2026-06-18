#!/usr/bin/env python3
"""Audit note-to-PDF consistency for a literature library."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


DEFAULT_CATEGORIES = ["故障诊断", "综述", "迁移学习"]


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def parse_scalar(raw: str) -> Any:
    value = raw.strip()
    if not value:
        return ""
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part.strip()) for part in inner.split(",")]
    return value


def parse_frontmatter(text: str) -> dict[str, Any]:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    lines = parts[1].splitlines()
    data: dict[str, Any] = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#") or ":" not in line:
            i += 1
            continue
        if line.startswith((" ", "\t")):
            i += 1
            continue
        key, raw = line.split(":", 1)
        key = key.strip()
        raw = raw.strip()
        if raw:
            data[key] = parse_scalar(raw)
            i += 1
            continue
        values: list[Any] = []
        i += 1
        while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("\t")):
            item = lines[i].strip()
            if item.startswith("-"):
                values.append(parse_scalar(item[1:].strip()))
            i += 1
        data[key] = values
    return data


def clean_pdf_path(raw: Any) -> Path | None:
    if raw is None:
        return None
    text = str(raw).strip().strip("`").strip("<>")
    if not text:
        return None
    if text.lower().startswith("file:///"):
        text = text[8:]
    text = text.replace("/", "\\")
    return Path(text)


def norm(path: Path) -> str:
    try:
        return str(path.resolve()).casefold()
    except OSError:
        return str(path).casefold()


def iter_notes(notes_root: Path, categories: list[str]) -> list[dict[str, Any]]:
    notes: list[dict[str, Any]] = []
    for category in categories:
        category_dir = notes_root / category
        if not category_dir.exists():
            continue
        for path in sorted(category_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            meta = parse_frontmatter(text)
            pdf = clean_pdf_path(meta.get("pdf"))
            notes.append({"path": path, "category": category, "meta": meta, "pdf": pdf})
    return notes


def iter_pdfs(pdf_root: Path, categories: list[str]) -> list[Path]:
    pdfs: list[Path] = []
    for category in categories:
        category_dir = pdf_root / category
        if category_dir.exists():
            pdfs.extend(sorted(category_dir.rglob("*.pdf")))
    return pdfs


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Audit literature notes and PDFs without moving or deleting files.")
    parser.add_argument("--notes-root", required=True, help="Root folder containing category note folders.")
    parser.add_argument("--pdf-root", required=True, help="Root folder containing category PDF folders.")
    parser.add_argument("--categories", nargs="+", default=DEFAULT_CATEGORIES, help="Category folder names.")
    parser.add_argument("--json-out", help="Optional JSON report path.")
    args = parser.parse_args()

    notes_root = Path(args.notes_root)
    pdf_root = Path(args.pdf_root)
    if not notes_root.exists():
        raise SystemExit(f"Notes root not found: {notes_root}")
    if not pdf_root.exists():
        raise SystemExit(f"PDF root not found: {pdf_root}")

    notes = iter_notes(notes_root, args.categories)
    all_pdfs = iter_pdfs(pdf_root, args.categories)
    referenced = {norm(note["pdf"]) for note in notes if note["pdf"]}

    notes_without_pdf = [note for note in notes if not note["pdf"]]
    missing_pdfs = [note for note in notes if note["pdf"] and not note["pdf"].exists()]
    orphan_pdfs = [pdf for pdf in all_pdfs if norm(pdf) not in referenced]
    malformed_names = [
        pdf for pdf in all_pdfs if not re.match(r"^\[\d{2}-.+?\] .+ \(\d{4}\)\.pdf$", pdf.name)
    ]

    report = {
        "notes_root": str(notes_root),
        "pdf_root": str(pdf_root),
        "categories": args.categories,
        "note_count": len(notes),
        "pdf_count": len(all_pdfs),
        "notes_without_pdf": [str(note["path"]) for note in notes_without_pdf],
        "missing_pdfs": [{"note": str(note["path"]), "pdf": str(note["pdf"])} for note in missing_pdfs],
        "orphan_pdfs": [str(pdf) for pdf in orphan_pdfs],
        "malformed_pdf_names": [str(pdf) for pdf in malformed_names],
    }

    print("# Literature Library Audit")
    print(f"Notes: {len(notes)}")
    print(f"PDFs: {len(all_pdfs)}")
    print(f"Notes without pdf field: {len(notes_without_pdf)}")
    print(f"Missing referenced PDFs: {len(missing_pdfs)}")
    print(f"Orphan PDFs in category folders: {len(orphan_pdfs)}")
    print(f"PDFs with nonstandard names: {len(malformed_names)}")

    for heading, items in [
        ("Notes without pdf field", report["notes_without_pdf"]),
        ("Missing referenced PDFs", report["missing_pdfs"]),
        ("Orphan PDFs", report["orphan_pdfs"]),
        ("Nonstandard PDF names", report["malformed_pdf_names"]),
    ]:
        if not items:
            continue
        print(f"\n## {heading}")
        for item in items:
            print(f"- {item}")

    if args.json_out:
        out = Path(args.json_out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nJSON report: {out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
