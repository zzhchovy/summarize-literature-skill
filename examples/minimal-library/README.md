# Minimal Literature Library Example

This tiny library demonstrates the note format expected by `summarize-literature`.

It intentionally does not include real PDFs. The `pdf` field points to an example path so that users can see the linking convention without adding binary files to the repository.

```text
minimal-library/
├── pdf-root/
│   ├── 故障诊断/
│   ├── 综述/
│   └── 迁移学习/
└── notes-root/
    ├── 故障诊断/
    ├── 综述/
    └── 迁移学习/
```

To try the scripts on this example, create matching placeholder PDFs or run the smoke test:

```powershell
python tests\smoke_test.py
```
