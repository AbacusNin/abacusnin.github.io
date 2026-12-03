"""Human-readable reporting and spreadsheet-safe interchange."""
from __future__ import annotations

import csv
import io
import re

from .assessment import assess_document


def safe_csv(value) -> str:
    """Keep cells from executing as formulas when opened in spreadsheet programs."""
    text = "" if value is None else str(value)
    # Leading controls/space can conceal spreadsheet formula prefixes.
    if re.match(r"^[\x00-\x20]*[=+@-]", text) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


def export_csv(document: dict) -> str:
    assessment = assess_document(document)
    result_map = {row["asset_id"]: row for row in assessment["results"]}
    fields = ["id", "name", "asset_type", "owner", "location", "algorithm", "purpose", "key_bits", "protocol", "version",
              "evidence_type", "evidence_ref", "observed_at", "internet_exposed", "criticality", "hardware_bound",
              "confidentiality_years", "migration_years", "vendor_status", "migration_status", "target", "due_date",
              "depends_on", "category", "priority", "next_action", "notes"]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for asset in document["assets"]:
        row = {**asset, **result_map[asset["id"]]}
        row["depends_on"] = "; ".join(asset.get("depends_on", []))
        writer.writerow({key: safe_csv(row.get(key)) for key in fields})
    return output.getvalue()


def _md(value) -> str:
    text = "" if value is None else str(value)
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"([\\`*{}_\[\]()!|#])", r"\\\1", text)
    return text.replace("\r", " ").replace("\n", " ")


def markdown_report(document: dict) -> str:
    assessment = assess_document(document)
    engagement = document["engagement"]
    metrics = assessment["metrics"]
    lines = ["# Cryptographic discovery and migration review", "",
             f"**Organization:** {_md(engagement['organization']) or 'Not recorded'}  ",
             f"**Engagement:** {_md(engagement['id'])}  ",
             f"**Mode / profile:** {_md(engagement['mode'])} / {_md(engagement['profile'])}  ",
             f"**Assessment date:** {_md(engagement['assessment_date'])}  ",
             f"**Scope:** {_md(engagement['scope']) or 'Not recorded'}  ",
             f"**Authorization reference:** {_md(engagement['authorization_ref']) or 'Not recorded'}", "",
             "This report supports investigation and migration planning. It is not a security certification, CNSA compliance determination, or prediction of quantum capability. Observed, configured, declared, and inferred evidence remain distinct.", "",
             "## Inventory and coverage", "",
             f"Recorded assets: {metrics['assets']}. Evidence gaps: {metrics['evidence_gaps']}. First-wave investigations/planning: {metrics['first_wave']}. Operator-recorded verified migrations: {metrics['verified_migrations_recorded']}.", "",
             f"Coverage surfaces marked assessed: {metrics['coverage_assessed']} of {metrics['coverage_total']}. This is a coverage count, not a PQC readiness score.", ""]
    if not document["assets"]:
        lines.extend(["**No assets are recorded. No security conclusion can be drawn from an empty inventory.**", ""])
    lines.extend(["| Surface | Status | Method | Limitations |", "|---|---|---|---|"])
    for row in document["coverage"]:
        lines.append("| " + " | ".join(_md(row[k]) for k in ("surface", "status", "method", "limitations")) + " |")
    lines.extend(["", "## Asset findings", ""])
    by_id = {a["id"]: a for a in document["assets"]}
    for result in sorted(assessment["results"], key=lambda r: (r["priority"], r["asset_id"])):
        asset = by_id[result["asset_id"]]
        lines.extend([f"### {_md(asset['name'])}", "",
                      f"**Record:** {_md(asset['id'])}  ",
                      f"**Triage:** {result['priority']} - {_md(result['label'])}  ",
                      f"**Algorithm / purpose:** {_md(asset['algorithm'])} / {_md(asset['purpose'])}  ",
                      f"**Evidence:** {_md(asset['evidence_type'])}; {_md(asset['evidence_ref']) or 'Missing'}  ",
                      f"**Owner / migration status:** {_md(asset['owner']) or 'Unassigned'} / {_md(asset['migration_status'])}", ""])
        if asset.get("depends_on"):
            lines.extend(["**Dependencies:** " + ", ".join(_md(x) for x in asset["depends_on"]), ""])
        lines.extend("- " + _md(reason) for reason in result["reasons"])
        lines.extend(["", "**Evidence limitation:** " + _md(result["evidence_warning"]), "",
                      "**Next action:** " + _md(result["next_action"]), ""])
        if asset["notes"]:
            lines.extend(["**Operator notes:** " + _md(asset["notes"]), ""])
    lines.extend(["## Action register", "", "| Action | Owner | Due | Status | Evidence |", "|---|---|---|---|---|"])
    for action in document["actions"]:
        lines.append("| " + " | ".join(_md(action[k]) for k in ("title", "owner", "due_date", "status", "evidence_ref")) + " |")
    if not document["actions"]:
        lines.extend(["", "No actions have been recorded; this does not mean that no action is needed."])
    lines.extend(["", "## Sources", ""])
    for source in document["sources"]:
        lines.append(f"- {_md(source['title'])}: {_md(source['url'])} (status: {_md(source['status'])}; checked: {_md(source['checked_at'])})")
    if not document["sources"]:
        lines.append("No engagement-specific sources recorded.")
    if document.get("collector"):
        collector = document["collector"]
        lines.extend(["", "## Collection limits", "", _md(collector.get("notice", "")), ""])
        for name, value in collector.get("counts", {}).items():
            lines.append(f"- {_md(name.replace('_', ' '))}: {_md(value)}")
        lines.append(f"- File count limit reached: {_md(collector.get('file_limit_reached', 'unknown'))}")
    lines.extend(["", f"Policy version: {_md(assessment['policy_version'])}.", ""])
    return "\n".join(lines)
