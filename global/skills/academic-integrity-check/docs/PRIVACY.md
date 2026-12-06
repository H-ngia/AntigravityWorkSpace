# Privacy & Security Policy

- **Local-First:** Full manuscripts are never uploaded to external APIs or LLMs.
- **Minimal Query Disclosure:** When `--allow-network` is enabled, only DOIs are sent to `api.crossref.org`.
- **Input Hardening:** `security.py` enforces a 50 MB size cap, allowed extension whitelist, path resolution, prompt-injection sanitization, and log redaction.
