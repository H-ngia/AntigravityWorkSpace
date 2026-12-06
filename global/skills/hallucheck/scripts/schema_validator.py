"""Lightweight JSON Schema Validator for HalluCheck Audit Reports.
Validates generated JSON audit reports against schemas/audit_report.schema.json
without requiring external `jsonschema` package installation.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple


SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas"
DEFAULT_SCHEMA_PATH = SCHEMAS_DIR / "audit_report.schema.json"


def _check_type(value: Any, expected: Any) -> bool:
    type_map = {
        "string": str,
        "integer": int,
        "number": (int, float),
        "boolean": bool,
        "object": dict,
        "array": list,
        "null": type(None),
    }
    if isinstance(expected, list):
        return any(_check_type(value, t) for t in expected)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    py_t = type_map.get(expected)
    if py_t is None:
        return True
    if expected == "number" and isinstance(value, bool):
        return False
    return isinstance(value, py_t)


def _validate_node(value: Any, schema: Dict[str, Any], path: str, errors: List[str]) -> None:
    if "type" in schema and not _check_type(value, schema["type"]):
        errors.append(f"{path}: expected type {schema['type']}, got {type(value).__name__}")
        return

    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {value!r}")

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value {value!r} not in allowed enum {schema['enum']}")

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: string shorter than minLength {schema['minLength']}")
        if "pattern" in schema and not re.match(schema["pattern"], value):
            errors.append(f"{path}: string {value!r} does not match pattern {schema['pattern']}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: value {value} < minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: value {value} > maximum {schema['maximum']}")

    if isinstance(value, dict):
        for req_key in schema.get("required", []):
            if req_key not in value:
                errors.append(f"{path}: missing required key '{req_key}'")
        props = schema.get("properties", {})
        for k, sub_schema in props.items():
            if k in value:
                _validate_node(value[k], sub_schema, f"{path}.{k}", errors)

    if isinstance(value, list) and "items" in schema:
        item_schema = schema["items"]
        for idx, item in enumerate(value):
            _validate_node(item, item_schema, f"{path}[{idx}]", errors)


def validate_report_dict(
    report: Dict[str, Any],
    schema_path: Path | str | None = None,
) -> Tuple[bool, List[str]]:
    """Validate an audit report dictionary against audit_report.schema.json.
    Returns (is_valid, list_of_error_messages).
    """
    sp = Path(schema_path) if schema_path else DEFAULT_SCHEMA_PATH
    if not sp.exists():
        return False, [f"Schema file not found: {sp}"]

    schema = json.loads(sp.read_text(encoding="utf-8"))
    errors: List[str] = []
    _validate_node(report, schema, "$", errors)
    return len(errors) == 0, errors


def validate_against_schema(
    data: Any,
    schema_name: str,
) -> Tuple[bool, List[str]]:
    """Validate an object against a named JSON schema inside schemas/."""
    sp = Path(schema_name)
    if not sp.is_absolute():
        candidate = SCHEMAS_DIR / schema_name
        if not candidate.exists() and not schema_name.endswith(".schema.json"):
            candidate = SCHEMAS_DIR / f"{schema_name}.schema.json"
        sp = candidate
    if not sp.exists():
        return False, [f"Schema file not found: {sp}"]
    schema = json.loads(sp.read_text(encoding="utf-8"))
    errors: List[str] = []
    _validate_node(data, schema, "$", errors)
    return len(errors) == 0, errors


def validate_report_file(
    report_path: Path | str,
    schema_path: Path | str | None = None,
) -> Tuple[bool, List[str]]:
    """Load a JSON report file and validate it against the schema."""
    rp = Path(report_path)
    if not rp.exists():
        return False, [f"Report file not found: {rp}"]
    try:
        data = json.loads(rp.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return False, [f"Invalid JSON: {exc}"]
    return validate_report_dict(data, schema_path=schema_path)
