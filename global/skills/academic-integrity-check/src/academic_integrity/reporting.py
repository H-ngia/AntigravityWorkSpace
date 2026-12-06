"""Report generator for QUICK CHECK and DETAILED AUDIT in Markdown, JSON, and HTML."""
import datetime
import html
import json
import os
import re
from typing import Any, Dict


def _safe_stem(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_\-]+", "_", name).strip("_") or "document"


def export_reports(
    audit_result: Dict[str, Any],
    reports_dir: str,
    mode: str = "QUICK_CHECK",
) -> Dict[str, str]:
    """Export Markdown, JSON (schema_version 1.0.0), and HTML reports."""
    os.makedirs(reports_dir, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    doc_stem = _safe_stem(os.path.splitext(os.path.basename(audit_result["document"]["source_path"]))[0])
    base = f"integrity_report_{doc_stem}_{ts}"

    # 1. JSON
    json_path = os.path.join(reports_dir, f"{base}.json")
    payload = {
        "schema_version": "1.0.0",
        "mode": mode,
        "generated_at": datetime.datetime.now().isoformat(),
        **audit_result,
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    # 2. Markdown
    sim = audit_result["similarity_findings"]
    cit = audit_result["citation_findings"]
    ai_f = audit_result["ai_findings"]
    integ = audit_result["integrity_findings"]
    doc = audit_result["document"]

    md_lines = [
        f"# Academic Integrity Report ({mode})",
        "",
        "## 1. Document Information",
        f"- **Title:** {doc['title']}",
        f"- **Format:** {doc['file_format']}",
        f"- **Domain Profile:** {audit_result['domain_profile']}",
        f"- **Paragraphs / Chunks:** {doc['chunk_count']}",
        f"- **Equations Preserved:** {doc['equation_count']}",
        "",
        "## 2. Overall Audit Status",
        f"- **Similarity Findings:** {len(sim)}",
        f"- **Citation Findings:** {len(cit)}",
        f"- **AI Writing Review Signals:** {sum(1 for a in ai_f if a['flagged_for_review'])} / {len(ai_f)} paragraphs flagged for human review",
        f"- **Research Integrity Observations:** {len(integ)}",
        "",
        "> **Disclaimer:** This report is an independent pre-submission review assistant. It does NOT replace Turnitin, iThenticate, Crossref Similarity Check, or human academic judgment.",
        "",
    ]

    if mode == "DETAILED_AUDIT":
        md_lines.append("## 3. Similarity Findings (Passage-by-Passage)")
        for s in sim:
            md_lines.append(
                f"- **[{s['classification']}]** `{s['document_location']}` (score={s['matching_score']}, method={s['matching_method']}) -> Source: *{s['source_title']}* ({s['doi_or_url'] or 'local'}) | Action: {s['recommended_review_action']}"
            )
        if not sim:
            md_lines.append("- No significant overlaps detected against the loaded reference corpus.")

        md_lines.extend(["", "## 4. Citation Audit"])
        for c in cit:
            md_lines.append(f"- **`{c['ref_id']}`** [{c['status']}]: {c['details']} (DOI: `{c['doi'] or 'none'}`)")
        if not cit:
            md_lines.append("- No bibliography entries parsed.")

        md_lines.extend(["", "## 5. AI Writing Signals (Non-Conclusive)"])
        for a in ai_f:
            if a["flagged_for_review"]:
                md_lines.append(f"- `{a['location']}` (words={a['word_count']}, lang={a['language_status']}): {a['note']}")

        md_lines.extend(["", "## 6. Research Integrity & Provenance"])
        for i_f in integ:
            md_lines.append(f"- **[{i_f['severity']} / {i_f['category']}]** `{i_f['location']}`: {i_f['recommendation']}")
    else:
        md_lines.extend([
            "## 3. Priority Actions",
            "- Review any `DIRECT_COPYING` or `PARAPHRASED_OVERLAP` items in the full JSON/HTML report.",
            "- Resolve `UNVERIFIED`, `MISMATCH`, or `RETRACTED` citations before submission.",
            "- Manually review paragraphs flagged for structural uniformity or unsupported novelty claims.",
        ])

    md_text = "\n".join(md_lines) + "\n"
    md_path = os.path.join(reports_dir, f"{base}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text)

    # 3. HTML
    html_path = os.path.join(reports_dir, f"{base}.html")
    escaped_body = html.escape(md_text)
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Academic Integrity Report — {html.escape(doc['title'])}</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; line-height: 1.6; color: #1e293b; }}
  pre {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 1.25rem; white-space: pre-wrap; }}
</style>
</head>
<body>
<h1>Academic Integrity &amp; Similarity Audit ({html.escape(mode)})</h1>
<pre>{escaped_body}</pre>
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_doc)

    return {"json": json_path, "markdown": md_path, "html": html_path}
