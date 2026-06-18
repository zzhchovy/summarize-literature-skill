#!/usr/bin/env python3
"""Extract one PDF to text with MarkItDown."""

from __future__ import annotations

import argparse
import subprocess
import sys
from shutil import which
from pathlib import Path


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def run_markitdown_cli(pdf: Path, command: str) -> str | None:
    executable = which(command)
    if not executable:
        return None
    completed = subprocess.run(
        [executable, str(pdf)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode != 0:
        sys.stderr.write(completed.stderr)
        raise SystemExit(completed.returncode)
    return completed.stdout


def run_markitdown_api(pdf: Path) -> str:
    try:
        from markitdown import MarkItDown
    except ImportError as exc:
        raise SystemExit(
            "MarkItDown is not installed. Install it with: pip install 'markitdown[pdf]'"
        ) from exc

    converter = MarkItDown(enable_plugins=False)
    result = converter.convert(str(pdf))
    return result.text_content


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Extract PDF text using MarkItDown.")
    parser.add_argument("pdf", help="Input PDF path")
    parser.add_argument("-o", "--out", help="Output text path. Defaults to PDF path with .txt suffix.")
    parser.add_argument("--markitdown-command", default="markitdown", help="MarkItDown CLI command name.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output file.")
    parser.add_argument("--min-chars", type=int, default=200, help="Warn if extracted text is shorter than this.")
    args = parser.parse_args()

    pdf = Path(args.pdf).expanduser().resolve()
    if not pdf.exists():
        raise SystemExit(f"PDF not found: {pdf}")
    if pdf.suffix.lower() != ".pdf":
        raise SystemExit(f"Input is not a PDF: {pdf}")

    out = Path(args.out).expanduser().resolve() if args.out else pdf.with_suffix(".txt")
    if out.exists() and not args.overwrite:
        raise SystemExit(f"Output exists; pass --overwrite to replace it: {out}")

    text = run_markitdown_cli(pdf, args.markitdown_command)
    if text is None:
        text = run_markitdown_api(pdf)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")

    print(f"Wrote: {out}")
    print(f"Characters: {len(text)}")
    if len(text.strip()) < args.min_chars:
        print("Warning: extracted text is very short; the PDF may be scanned or markitdown may need OCR.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
