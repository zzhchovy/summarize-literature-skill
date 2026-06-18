#!/usr/bin/env python3
"""Extract one PDF to text with markitdown."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def run_markitdown(pdf: Path, python_exe: str) -> subprocess.CompletedProcess[str]:
    command = [python_exe, "-m", "markitdown", str(pdf)]
    try:
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except FileNotFoundError as exc:
        raise SystemExit(f"Python executable not found: {python_exe}") from exc


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Extract PDF text using markitdown.")
    parser.add_argument("pdf", help="Input PDF path")
    parser.add_argument("-o", "--out", help="Output text path. Defaults to PDF path with .txt suffix.")
    parser.add_argument("--python", default=sys.executable, help="Python executable with markitdown installed.")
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

    completed = run_markitdown(pdf, args.python)
    if completed.returncode != 0:
        sys.stderr.write(completed.stderr)
        raise SystemExit(completed.returncode)

    text = completed.stdout
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")

    print(f"Wrote: {out}")
    print(f"Characters: {len(text)}")
    if len(text.strip()) < args.min_chars:
        print("Warning: extracted text is very short; the PDF may be scanned or markitdown may need OCR.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
