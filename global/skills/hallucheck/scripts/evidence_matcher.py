"""Evidence Matrix Generator Module for `/hallucheck` v2.0.0.
Builds mandatory Claim -> Reference -> Evidence -> Assessment traceability mappings
and renders Markdown, JSON, and HTML Evidence Matrices.
"""

from __future__ import annotations

import html
from typing import Any, Dict, List


def _map_support_label(v2_status: str) -> str:
    return {
        "DIRECT_SUPPORT": "Direct",
        "PARTIAL_SUPPORT": "Partial",
        "INDIRECT_SUPPORT": "Indirect",
        "CONTEXT_MISMATCH": "Context Mismatch",
        "MISREPRESENTED": "Misrepresented",
        "CONTRADICTED": "Contradictory",
        "UNSUPPORTED": "None",
        "UNVERIFIABLE": "Unverified",
    }.get(v2_status, "Unverified")


def _map_row_status(v2_status: str, claim_status: str) -> str:
    return {
        "DIRECT_SUPPORT": "Verified",
        "PARTIAL_SUPPORT": "Partial",
        "INDIRECT_SUPPORT": "Indirect",
        "CONTEXT_MISMATCH": "Mismatch",
        "MISREPRESENTED": "Misrepresented",
        "CONTRADICTED": "Contradicted",
        "UNSUPPORTED": "Unsupported",
        "UNVERIFIABLE": "Unverifiable",
    }.get(v2_status, claim_status)


def build_evidence_matrix(
    claims: List[Dict[str, Any]],
    references: List[Dict[str, Any]],
    citation_audits: List[Dict[str, Any]],
    evidence_records: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Construct the Evidence Matrix (tabular rows + hierarchical claim traceability trees)."""
    ev_by_id = {e["evidence_id"]: e for e in evidence_records}
    cits_by_claim: Dict[str, List[Dict[str, Any]]] = {}
    for c in citation_audits:
        cits_by_claim.setdefault(c["claim_id"], []).append(c)

    rows: List[Dict[str, Any]] = []
    claim_trees: List[Dict[str, Any]] = []

    for clm in claims:
        cid = clm["claim_id"]
        ctext = clm.get("claim_text") or clm.get("raw_text", "")
        linked_cits = cits_by_claim.get(cid, [])

        ref_branches: List[Dict[str, Any]] = []
        if not linked_cits:
            # Uncited claim still appears in matrix if quantitative/scientific, or tracked concisely
            rows.append({
                "claim_id": cid,
                "claim_text": ctext[:140],
                "reference_id": "UNCITED",
                "evidence_id": None,
                "evidence_location": "No citation attached",
                "evidence_snippet": "",
                "evidence_level": "none",
                "support": "None" if clm["verification_status"] != "VERIFIED" else "Direct",
                "status": clm["verification_status"],
            })
        else:
            for ca in linked_cits:
                ev = ev_by_id.get(ca.get("evidence_id") or "")
                v2_sup = ca.get("support_classification", ca.get("context_status", "UNVERIFIABLE"))
                ev_loc = (ev or {}).get("page_or_section") or ca.get("evidence_location", "Unavailable")
                ev_lvl = (ev or {}).get("evidence_level") or ca.get("evidence_level", "none")
                if ev_lvl == "abstract_only" and "abstract" not in ev_loc.lower():
                    ev_loc = f"Abstract ({ev_loc})"
                snippet = (ev or {}).get("evidence_text") or ca.get("evidence_snippet") or ""

                rows.append({
                    "claim_id": cid,
                    "claim_text": ctext[:140],
                    "reference_id": ca.get("ref_id") or f"ORPHAN:{ca['in_text_marker']}",
                    "evidence_id": ca.get("evidence_id"),
                    "evidence_location": ev_loc,
                    "evidence_snippet": snippet[:200],
                    "evidence_level": ev_lvl,
                    "support": _map_support_label(v2_sup),
                    "status": _map_row_status(v2_sup, clm["verification_status"]),
                })
                ref_branches.append({
                    "reference_id": ca.get("ref_id") or ca["in_text_marker"],
                    "evidence_snippet": snippet[:200],
                    "source_location": ev_loc,
                    "evidence_level": ev_lvl,
                    "support_assessment": v2_sup,
                })

        claim_trees.append({
            "claim_id": cid,
            "claim_text": ctext[:160],
            "references": ref_branches,
            "final_claim_assessment": clm["verification_status"],
        })

    return {
        "rows": rows,
        "claim_trees": claim_trees,
        "summary": {
            "total_rows": len(rows),
            "cited_pairs": len(citation_audits),
            "uncited_claims": sum(1 for r in rows if r["reference_id"] == "UNCITED"),
        },
    }


def _esc_md(val: Any) -> str:
    return str(val if val is not None else "").replace("|", "\\|").replace("\n", " ").strip()


def render_evidence_matrix_table_markdown(matrix: Dict[str, Any]) -> str:
    """Render Markdown Evidence Matrix table (PART V format)."""
    rows = matrix.get("rows", [])
    if not rows:
        return "*No claims or evidence pairs in scope.*"
    lines = [
        "| Claim ID | Claim | Reference | Evidence | Support | Level | Status |",
        "| :--- | :--- | :--- | :--- | :---: | :---: | :--- |",
    ]
    for r in rows:
        c_short = r["claim_text"][:75] + ("..." if len(r["claim_text"]) > 75 else "")
        lines.append(
            f"| {r['claim_id']} | {_esc_md(c_short)} | {_esc_md(r['reference_id'])} | "
            f"{_esc_md(r['evidence_location'])} | {r['support']} | `{r['evidence_level']}` | **{r['status']}** |"
        )
    return "\n".join(lines)


def render_evidence_matrix_tree_text(matrix: Dict[str, Any]) -> str:
    """Render hierarchical Claim -> Reference -> Evidence traceability tree."""
    trees = matrix.get("claim_trees", [])
    lines: List[str] = []
    for t in trees:
        lines.append(f"{t['claim_id']}: {t['claim_text'][:95]}")
        refs = t.get("references", [])
        for idx, b in enumerate(refs):
            branch_char = "└──" if idx == len(refs) - 1 else "├──"
            lines.append(f"  {branch_char} {b['reference_id']}")
            snip = (b["evidence_snippet"] or "None found").replace("\n", " ")[:95]
            lines.append(f"  │    ├── Evidence snippet: {snip}")
            lines.append(f"  │    ├── Source location: {b['source_location']} [{b['evidence_level']}]")
            lines.append(f"  │    └── Support assessment: {b['support_assessment']}")
        lines.append(f"  └── Final claim assessment: {t['final_claim_assessment']}")
    return "\n".join(lines) if lines else "No cited claims."


def render_evidence_matrix_markdown(
    matrix: Dict[str, Any],
    audit_id: str = "",
    target_source: str = "",
    audit_mode: str = "",
    timestamp: str = "",
) -> str:
    """Render standalone Markdown Evidence Matrix document."""
    tbl = render_evidence_matrix_table_markdown(matrix)
    tree = render_evidence_matrix_tree_text(matrix)
    return (
        f"# Evidence Matrix — `/hallucheck` (`{audit_id}`)\n\n"
        f"> **Target:** `{target_source}`  \n"
        f"> **Audit Mode:** `{audit_mode}`  \n"
        f"> **Generated:** `{timestamp}`\n\n"
        f"## 1. Claim–Reference–Evidence Mapping Table\n\n{tbl}\n\n"
        f"## 2. Hierarchical Claim Traceability Tree\n\n```text\n{tree}\n```\n"
    )


def render_evidence_matrix_html(matrix: Dict[str, Any]) -> str:
    """Render Evidence Matrix HTML section block."""
    trs = ""
    for r in matrix.get("rows", []):
        st = r["status"]
        trs += (
            f"<tr><td>{html.escape(r['claim_id'])}</td>"
            f"<td>{html.escape(r['claim_text'][:110])}</td>"
            f"<td><code>{html.escape(str(r['reference_id']))}</code></td>"
            f"<td>{html.escape(str(r['evidence_location']))}</td>"
            f"<td>{html.escape(str(r['support']))}</td>"
            f"<td><code>{html.escape(str(r['evidence_level']))}</code></td>"
            f"<td><span class='badge badge-{st.upper()}'>{html.escape(st)}</span></td></tr>"
        )
    tree = html.escape(render_evidence_matrix_tree_text(matrix))
    return (
        f"<div class='card'><h2>Section D — Evidence Matrix</h2>"
        f"<table><thead><tr><th>Claim ID</th><th>Claim</th><th>Reference</th><th>Evidence Location</th><th>Support</th><th>Level</th><th>Status</th></tr></thead>"
        f"<tbody>{trs or '<tr><td colspan=\"7\">No matrix rows.</td></tr>'}</tbody></table>"
        f"<h3>Traceability Tree</h3><pre class='tree'>{tree}</pre></div>"
    )
