"""Privacy-first and security guardrails for document ingestion and API queries."""
import os
import re
from pathlib import Path

MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB limit
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".tex", ".md", ".txt", ".bib", ".ris", ".json"}

_PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"system\s*prompt\s*:", re.IGNORECASE),
    re.compile(r"<\s*script\b", re.IGNORECASE),
]


class SecurityError(ValueError):
    """Raised when an input file violates security or size policies."""


def validate_input_path(file_path: str) -> Path:
    """Validate that the input file exists, is a regular file, has an allowed extension, and is within size limits."""
    if not file_path or not isinstance(file_path, str):
        raise SecurityError("Empty or invalid file path.")
    p = Path(file_path).resolve()
    if not p.exists() or not p.is_file():
        raise SecurityError(f"File does not exist or is not a regular file: {p}")
    ext = p.suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise SecurityError(f"Unsupported or disallowed file extension: {ext}")
    size = p.stat().st_size
    if size > MAX_FILE_SIZE_BYTES:
        raise SecurityError(f"File exceeds maximum allowed size ({MAX_FILE_SIZE_BYTES} bytes): {size}")
    return p


def sanitize_untrusted_text(text: str) -> str:
    """Neutralize embedded instruction-like patterns in untrusted manuscripts without altering academic prose."""
    cleaned = text
    for pat in _PROMPT_INJECTION_PATTERNS:
        cleaned = pat.sub("[FILTERED_EMBEDDED_DIRECTIVE]", cleaned)
    return cleaned


def redact_for_log(text: str, max_len: int = 80) -> str:
    """Never log full manuscripts; truncate and strip newlines."""
    single = " ".join(text.split())
    if len(single) <= max_len:
        return single
    return single[:max_len] + "...[REDACTED]"
