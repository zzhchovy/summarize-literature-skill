# summarize-literature-skill

`summarize-literature` is a Codex Skill that turns a research literature-management SOP into an executable AI workflow. It is not a generic paper summarizer: it helps an agent organize a reusable literature library from PDF intake to structured Markdown notes, Obsidian-compatible indexes, and consistency audits.

The skill was distilled from a real workflow that screened a batch of PDFs, classified relevant papers, generated high-value notes, and aligned PDF files with an Obsidian-style knowledge base.

## What It Does

- Screens PDFs by reading metadata, abstract, and introduction before classification.
- Proposes safe categories and human-readable filenames.
- Extracts PDF text for full-paper reading with `markitdown`.
- Drafts structured Markdown literature notes with YAML front matter.
- Maintains Obsidian-compatible links between notes and source PDFs.
- Rebuilds a categorized literature index from note metadata.
- Audits missing PDF links, orphan PDFs, and nonstandard filenames.
- Keeps destructive operations behind preview and explicit user confirmation.

## Why This Is Different

Most paper-summary tools stop at "read this PDF and summarize it." This project focuses on a full research workflow:

```text
PDF intake
-> relevance screening
-> classification and naming
-> text extraction
-> structured note drafting
-> knowledge-card extraction
-> project-literature mapping
-> index rebuilding
-> PDF-note consistency auditing
```

The skill follows Codex Skill best practices:

- `SKILL.md` is concise and operational.
- Long methodology is stored in `references/`.
- Reusable note templates live in `assets/`.
- Repeatable and fragile operations are implemented as scripts.
- A minimal example library and smoke test make the workflow easy to verify after cloning.

## Repository Structure

```text
summarize-literature-skill/
├── README.md
├── LICENSE
├── requirements.txt
├── examples/
│   └── minimal-library/
├── tests/
│   └── smoke_test.py
└── summarize-literature/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── references/
    │   └── full-methodology.md
    ├── assets/
    │   ├── literature-note-template.md
    │   ├── knowledge-card-template.md
    │   └── project-literature-map-template.md
    └── scripts/
        ├── extract_pdf_text.py
        ├── audit_literature_library.py
        └── rebuild_literature_index.py
```

## Installation

Clone this repository and copy the skill folder into your Codex skills directory:

```powershell
git clone https://github.com/zzhchovy/summarize-literature-skill.git
Copy-Item -Recurse .\summarize-literature-skill\summarize-literature "$env:USERPROFILE\.codex\skills\"
```

Install optional Python dependencies for PDF text extraction:

```powershell
pip install -r requirements.txt
```

`markitdown[pdf]` is only required for PDF text extraction. The audit and index scripts use the Python standard library.

Run the smoke test:

```powershell
python tests\smoke_test.py
```

## Example Library Layout

Paths and categories are configurable. The following is only an example:

```text
F:\文献库\
├── 故障诊断\
├── 综述\
├── 迁移学习\
└── _orphans\

F:\ObsidianVault\07-参考\文献\
├── 故障诊断\
├── 综述\
├── 迁移学习\
├── _trash_mds\
└── 00-文献索引.md
```

You can replace the categories with your own, for example `大模型`, `能源系统`, `医学影像`, or `材料科学`.

## Usage Examples

### Ask Codex To Organize One Paper

```text
Use $summarize-literature to organize this PDF into a structured literature note.
PDF path: F:\文献库\_orphans\paper.pdf
PDF root: F:\文献库
Notes root: F:\ObsidianVault\07-参考\文献
Categories: 故障诊断, 综述, 迁移学习
```

### Ask Codex To Screen a Batch

```text
Use $summarize-literature to screen all PDFs under F:\文献库\_orphans.
Return a preview table with inferred topic, relevance, proposed category, filename, and next action.
Do not move, rename, or delete anything without my confirmation.
```

## Script Usage

Extract one PDF to text:

```powershell
python summarize-literature\scripts\extract_pdf_text.py "F:\文献库\_orphans\paper.pdf" -o "<scratch-dir>\paper.txt"
```

If the output file already exists, this command stops by default. Add `--overwrite` only after checking the existing file.

Audit notes and PDFs without modifying files:

```powershell
python summarize-literature\scripts\audit_literature_library.py `
  --notes-root "F:\ObsidianVault\07-参考\文献" `
  --pdf-root "F:\文献库" `
  --categories 故障诊断 综述 迁移学习
```

Preview a rebuilt literature index:

```powershell
python summarize-literature\scripts\rebuild_literature_index.py `
  --notes-root "F:\ObsidianVault\07-参考\文献" `
  --categories 故障诊断 综述 迁移学习
```

Write the rebuilt index only after reviewing the preview:

```powershell
python summarize-literature\scripts\rebuild_literature_index.py `
  --notes-root "F:\ObsidianVault\07-参考\文献" `
  --categories 故障诊断 综述 迁移学习 `
  --write
```

## Safety Boundary

The skill is designed to protect a research library by default.

Autonomous, low-risk actions:

- Read metadata or extracted text.
- Extract text into a temporary file.
- Draft Markdown notes with `status: draft`.
- Generate preview tables and audit reports.
- Rebuild an index preview.

Requires explicit user confirmation:

- Move or rename PDFs.
- Delete PDFs.
- Move or delete Markdown notes.
- Mark a draft note as `confirmed`.
- Modify an existing `confirmed` note.
- Clean `_orphans` or `_trash_mds`.
- Write a rebuilt index with `--write`.
- Overwrite an extracted text file with `--overwrite`.

PDFs must not be uploaded to external services unless the user explicitly approves that exact action.

## Design Notes

The long SOP is preserved in:

```text
summarize-literature/references/full-methodology.md
```

Codex should load it only when the user needs the full method, examples, prompts, or historical rationale. Routine tasks should rely on the concise `SKILL.md` and bundled scripts/templates.
