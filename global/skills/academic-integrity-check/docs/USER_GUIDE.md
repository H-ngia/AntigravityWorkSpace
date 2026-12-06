# User Guide

Invoke via Antigravity using `/integrity-check` or natural language ("Kiểm tra bài báo này"), or run directly from PowerShell:
```powershell
$env:PYTHONPATH = "C:\Users\PC\.gemini\config\skills\academic-integrity-check\src"
python -m academic_integrity.orchestrator "manuscript.pdf" --domain engineering --mode DETAILED_AUDIT --reports-dir "./reports"
```
Supported domains: `global`, `engineering`, `natural_science`, `computer_science`, `biomedical`, `social_science`, `humanities`.
