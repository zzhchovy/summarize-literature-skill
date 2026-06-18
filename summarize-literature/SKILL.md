---
name: summarize-literature
description: "Organize academic papers and PDFs into a literature library: screen relevance, classify papers, propose safe Chinese filenames, extract PDF text, draft structured Markdown literature notes, maintain Obsidian-compatible links, rebuild literature indexes, and audit PDF-note consistency. Use when the user asks to 整理论文, 总结文献, 生成文献笔记, 整理一批 PDF, 更新文献索引, 清理孤儿 PDF, or build a reusable paper-reading workflow."
---

# Summarize Literature

Use this skill to turn one PDF or a batch of papers into a safe, traceable literature workflow: PDF intake -> content screening -> classification and naming -> text extraction -> structured note draft -> index and link maintenance.

The original long SOP is preserved in `references/full-methodology.md`. Load it when the user needs the full method, examples, prompts, or the historical rationale. Keep this `SKILL.md` as the operational checklist.

## Default Library Model

Ask for or infer the user's actual library paths before writing files. The original SOP uses these example paths only:

- PDF root: `F:\文献库\`
- Note root: `F:\ObsidianVault\07-参考\文献\`
- Example categories: `故障诊断`, `综述`, `迁移学习`
- Inbox/orphans: `<pdf-root>\_orphans\`
- Discarded notes: `<notes-root>\_trash_mds\`

Treat these as configurable examples, not hard requirements. Support any user-provided category list such as `大模型`, `能源系统`, `医学影像`, or `综述`. Before writing, verify the actual paths exist. For temporary extracted text, prefer a scratch/temp directory outside the Obsidian vault and PDF library.

## Safety Rules

Autonomously perform low-risk work:

- Read PDF metadata or extracted text.
- Extract PDF text to a temporary file.
- Generate a Markdown note draft with `status: draft`.
- Scan and report missing links, orphan PDFs, and invalid front matter.
- Generate preview tables for proposed classifications, filenames, moves, or index updates.

Get explicit user confirmation before destructive or broad changes:

- Move, rename, or delete PDFs.
- Move or delete Markdown notes.
- Mark a note as `status: confirmed`.
- Modify an existing `confirmed` note.
- Clean `_orphans` or `_trash_mds`.
- Execute a batch rename/move plan.

Never upload PDFs to external services unless the user explicitly approves that exact action.

## Single Paper Workflow

1. Identify the PDF path and the target note root/PDF root.
2. Extract or read the abstract plus introduction, usually the first 2-3 pages.
3. Answer three screening questions:
   - Research object: bearing, gas turbine, thruster, medical image, etc.
   - Method: deep learning, signal processing, physical model, review, etc.
   - Relevance: direct, indirect, uncertain, or unrelated to the user's topic.
4. If unrelated, explain why and ask whether to leave it, delete it, or move it to `_orphans`.
5. If relevant, propose a category and a Chinese filename before moving:
   - `故障诊断`: new or improved diagnosis method/model/framework.
   - `综述`: survey, benchmark, systematic review, evaluation.
   - `迁移学习`: domain adaptation, cross-condition, few-shot, meta-learning, generalization.
   - If the user configured different categories, use those categories and explain the classification rationale.
6. Extract full text for reading. Use `scripts/extract_pdf_text.py` when `markitdown` is available.
7. Draft a note from `assets/literature-note-template.md`; keep `status: draft`.
8. Update or preview the index. Use `scripts/rebuild_literature_index.py` for deterministic index generation.

## Batch Workflow

1. Scan the target folder for PDFs.
2. Extract metadata or the first pages for each paper.
3. Build a screening table with columns: file, inferred topic, category suggestion, relevance, reason, next action.
4. Ask for confirmation before moving, renaming, deleting, or batch-writing notes.
5. Process confirmed papers with the single-paper workflow.
6. Run an audit report after the batch with `scripts/audit_literature_library.py`.

## Note Requirements

Each note should have YAML front matter:

```yaml
---
title: "English paper title"
authors: "First Author et al. (institution if known)"
year: 2026
category: "故障诊断"
pdf: "F:/文献库/故障诊断/[01-故障诊断] 中文标题 (2026).pdf"
status: draft
tags:
  - 域自适应
  - 轴承故障诊断
---
```

Required body sections:

- `# 核心结论`
- `## 基本信息`
- `## 摘要`
- `## 核心方法`
- `## 关键发现`
- `## 实验设置`
- `## 与本课题的关联`
- `## 个人评论`
- `## 延伸阅读`

Use `assets/knowledge-card-template.md` when a note contains reusable methodology, and `assets/project-literature-map-template.md` when the user wants to connect papers to a project.

## Bundled Resources

- `references/full-methodology.md`: full original SOP and detailed examples.
- `assets/literature-note-template.md`: complete Markdown note template.
- `assets/knowledge-card-template.md`: reusable knowledge-card template.
- `assets/project-literature-map-template.md`: project-to-literature mapping template.
- `scripts/extract_pdf_text.py`: run MarkItDown against one PDF and write a text file.
- `scripts/audit_literature_library.py`: report missing PDFs, notes without PDF links, and orphan PDFs; read-only by default.
- `scripts/rebuild_literature_index.py`: generate a categorized Markdown index; preview by default and write only with `--write`.

## Script Usage

```powershell
python scripts\extract_pdf_text.py "F:\文献库\故障诊断\paper.pdf" -o "<scratch-dir>\paper.txt"
python scripts\audit_literature_library.py --notes-root "F:\ObsidianVault\07-参考\文献" --pdf-root "F:\文献库"
python scripts\rebuild_literature_index.py --notes-root "F:\ObsidianVault\07-参考\文献"
```

For batch scripts, first run without write flags and show the user the preview/report. Use `--overwrite` or `--write` only after explicit user confirmation.
