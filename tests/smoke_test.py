#!/usr/bin/env python3
"""Smoke-test the bundled audit and index scripts on a temporary library."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "summarize-literature" / "scripts" / "audit_literature_library.py"
INDEX = ROOT / "summarize-literature" / "scripts" / "rebuild_literature_index.py"


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    completed = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode != 0:
        sys.stderr.write(completed.stdout)
        sys.stderr.write(completed.stderr)
        raise SystemExit(completed.returncode)
    return completed


def main() -> int:
    category = "故障诊断"
    with tempfile.TemporaryDirectory(prefix="summarize_literature_") as tmp:
        base = Path(tmp)
        notes_root = base / "notes"
        pdf_root = base / "pdfs"
        note_dir = notes_root / category
        pdf_dir = pdf_root / category
        note_dir.mkdir(parents=True)
        pdf_dir.mkdir(parents=True)

        pdf_path = pdf_dir / "[01-故障诊断] 示例轴承故障诊断方法 (2024).pdf"
        pdf_path.write_bytes(b"%PDF-1.4\n% placeholder for smoke test\n")

        note_path = note_dir / "[01-故障诊断] 示例轴承故障诊断方法 (2024).md"
        note_path.write_text(
            "\n".join(
                [
                    "---",
                    'title: "Example Bearing Fault Diagnosis Method"',
                    'title_cn: "示例轴承故障诊断方法"',
                    "year: 2024",
                    f'category: "{category}"',
                    f'pdf: "{pdf_path.as_posix()}"',
                    "status: draft",
                    "tags:",
                    "  - 示例",
                    "---",
                    "",
                    "# 核心结论",
                    "",
                    "示例笔记。",
                    "",
                ]
            ),
            encoding="utf-8",
        )

        audit = run(
            [
                sys.executable,
                str(AUDIT),
                "--notes-root",
                str(notes_root),
                "--pdf-root",
                str(pdf_root),
                "--categories",
                category,
            ]
        )
        index = run(
            [
                sys.executable,
                str(INDEX),
                "--notes-root",
                str(notes_root),
                "--categories",
                category,
            ]
        )

        assert "Missing referenced PDFs: 0" in audit.stdout
        assert "示例轴承故障诊断方法" in index.stdout
        assert not (notes_root / "00-文献索引.md").exists(), "index script should preview by default"

    print("Smoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
