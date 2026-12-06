"""Persistent Audit Database & Reproducibility Engine for `/hallucheck` v2.0.0.
Stores immutable versioned audit snapshots in SQLite (`audit_store.sqlite`) and
append-only JSONL (`audit_records.jsonl`), and supports `compare_audits` diffing.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_DB_DIR = Path(__file__).resolve().parent.parent / "audit_db"


def _ensure_sqlite(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS audits (
            audit_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            target_source TEXT NOT NULL,
            file_sha256 TEXT NOT NULL,
            file_version INTEGER NOT NULL,
            audit_mode TEXT NOT NULL,
            final_status TEXT NOT NULL,
            tool_version TEXT NOT NULL,
            source_urls_json TEXT NOT NULL,
            claims_json TEXT NOT NULL,
            references_json TEXT NOT NULL,
            evidence_json TEXT NOT NULL,
            findings_json TEXT NOT NULL,
            config_json TEXT NOT NULL,
            report_json TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def save_audit(
    report: Dict[str, Any],
    db_dir: Optional[Path | str] = None,
    tool_version: str = "2.0.0",
    audit_config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Persist an audit report into SQLite and JSONL without overwriting prior audits."""
    base = Path(db_dir) if db_dir else DEFAULT_DB_DIR
    base.mkdir(parents=True, exist_ok=True)
    sqlite_path = base / "audit_store.sqlite"
    jsonl_path = base / "audit_records.jsonl"

    audit_id = report["audit_id"]
    scope = report.get("scope", {})
    target_source = scope.get("target_source", "")
    file_hash = scope.get("file_sha256", "")

    conn = _ensure_sqlite(sqlite_path)
    try:
        # Compute monotonic file_version for this target_source (do not overwrite existing records)
        cur = conn.execute(
            "SELECT COALESCE(MAX(file_version), 0) FROM audits WHERE target_source = ?",
            (target_source,),
        )
        prev_max = cur.fetchone()[0] or 0
        file_version = int(prev_max) + 1

        # Collect source URLs from references & evidence
        urls: List[str] = []
        for r in report.get("references", []):
            for u in r.get("evidence_urls", []):
                if u and u not in urls:
                    urls.append(u)
        for ev in report.get("evidence_records", []):
            if ev.get("source_url") and ev["source_url"] not in urls:
                urls.append(ev["source_url"])

        conn.execute(
            """
            INSERT INTO audits (
                audit_id, timestamp, target_source, file_sha256, file_version,
                audit_mode, final_status, tool_version, source_urls_json,
                claims_json, references_json, evidence_json, findings_json,
                config_json, report_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                audit_id,
                report["timestamp"],
                target_source,
                file_hash,
                file_version,
                scope.get("audit_mode", "FULL"),
                report.get("final_audit_status", "REQUIRES_VERIFICATION"),
                tool_version,
                json.dumps(urls, ensure_ascii=False),
                json.dumps(report.get("claims", []), ensure_ascii=False),
                json.dumps(report.get("references", []), ensure_ascii=False),
                json.dumps(report.get("evidence_records", []), ensure_ascii=False),
                json.dumps(report.get("findings", []), ensure_ascii=False),
                json.dumps(audit_config or {"mode": scope.get("audit_mode", "FULL")}, ensure_ascii=False),
                json.dumps(report, ensure_ascii=False),
            ),
        )
        conn.commit()
    finally:
        conn.close()

    jsonl_entry = {
        "audit_id": audit_id,
        "timestamp": report["timestamp"],
        "target_source": target_source,
        "file_sha256": file_hash,
        "file_version": file_version,
        "tool_version": tool_version,
        "final_audit_status": report.get("final_audit_status"),
        "source_urls": urls,
        "summary": report.get("executive_summary", {}),
    }
    with open(jsonl_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(jsonl_entry, ensure_ascii=False) + "\n")

    return {
        "audit_id": audit_id,
        "file_version": file_version,
        "sqlite_path": str(sqlite_path),
        "jsonl_path": str(jsonl_path),
    }


def load_audit(audit_id: str, db_dir: Optional[Path | str] = None) -> Optional[Dict[str, Any]]:
    """Retrieve a stored full audit report dictionary by audit_id."""
    sqlite_path = (Path(db_dir) if db_dir else DEFAULT_DB_DIR) / "audit_store.sqlite"
    if not sqlite_path.exists():
        return None
    conn = sqlite3.connect(str(sqlite_path))
    try:
        cur = conn.execute(
            "SELECT file_version, tool_version, report_json FROM audits WHERE audit_id = ?",
            (audit_id,),
        )
        row = cur.fetchone()
        if not row:
            return None
        rep = json.loads(row[2])
        rep["_db_meta"] = {"file_version": row[0], "tool_version": row[1]}
        return rep
    finally:
        conn.close()


def list_audits(
    target_source: Optional[str] = None,
    db_dir: Optional[Path | str] = None,
) -> List[Dict[str, Any]]:
    """List historical audits in chronological order."""
    sqlite_path = (Path(db_dir) if db_dir else DEFAULT_DB_DIR) / "audit_store.sqlite"
    if not sqlite_path.exists():
        return []
    conn = sqlite3.connect(str(sqlite_path))
    try:
        if target_source:
            cur = conn.execute(
                "SELECT audit_id, timestamp, target_source, file_sha256, file_version, audit_mode, final_status FROM audits WHERE target_source = ? ORDER BY file_version ASC",
                (target_source,),
            )
        else:
            cur = conn.execute(
                "SELECT audit_id, timestamp, target_source, file_sha256, file_version, audit_mode, final_status FROM audits ORDER BY rowid ASC"
            )
        return [
            {
                "audit_id": r[0],
                "timestamp": r[1],
                "target_source": r[2],
                "file_sha256": r[3],
                "file_version": r[4],
                "audit_mode": r[5],
                "final_audit_status": r[6],
            }
            for r in cur.fetchall()
        ]
    finally:
        conn.close()


def compare_audits(
    old_audit_id: str,
    new_audit_id: str,
    db_dir: Optional[Path | str] = None,
) -> Dict[str, Any]:
    """Compare two stored audit runs to identify changed claims, statuses, and findings."""
    old_rep = load_audit(old_audit_id, db_dir=db_dir)
    new_rep = load_audit(new_audit_id, db_dir=db_dir)
    if not old_rep or not new_rep:
        raise ValueError(f"Audit ID not found in database: old={old_audit_id}, new={new_audit_id}")

    old_claims = { (c.get("claim_text") or c.get("raw_text", "")): c for c in old_rep.get("claims", []) }
    new_claims = { (c.get("claim_text") or c.get("raw_text", "")): c for c in new_rep.get("claims", []) }

    added_claims = [c for txt, c in new_claims.items() if txt not in old_claims]
    removed_claims = [c for txt, c in old_claims.items() if txt not in new_claims]
    status_changes = []
    for txt, nc in new_claims.items():
        if txt in old_claims:
            oc = old_claims[txt]
            if oc.get("verification_status") != nc.get("verification_status"):
                status_changes.append({
                    "claim_text": txt[:140],
                    "old_status": oc.get("verification_status"),
                    "new_status": nc.get("verification_status"),
                })

    old_fnd_keys = {(f["error_type"], f.get("original_text", "")[:80]) for f in old_rep.get("findings", [])}
    new_fnd_keys = {(f["error_type"], f.get("original_text", "")[:80]) for f in new_rep.get("findings", [])}

    return {
        "old_audit_id": old_audit_id,
        "new_audit_id": new_audit_id,
        "hash_changed": old_rep["scope"]["file_sha256"] != new_rep["scope"]["file_sha256"],
        "old_final_status": old_rep["final_audit_status"],
        "new_final_status": new_rep["final_audit_status"],
        "added_claims": [c.get("claim_text") or c.get("raw_text") for c in added_claims],
        "removed_claims": [c.get("claim_text") or c.get("raw_text") for c in removed_claims],
        "claim_status_changes": status_changes,
        "new_findings": sorted(list(new_fnd_keys - old_fnd_keys)),
        "resolved_findings": sorted(list(old_fnd_keys - new_fnd_keys)),
    }
