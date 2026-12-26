"""Inspection report rendering."""
import json
from typing import Any


def render_markdown(details: dict[str, Any]) -> str:
    """Render inspection details as a Markdown report."""
    inspection = details["inspection"]
    sections = [
        f"# {inspection['title']}",
        "",
        f"- **Organization:** {inspection['organization']}",
        f"- **Scope:** {inspection['scope']}",
        f"- **Status:** {inspection['status']}",
        f"- **Created:** {inspection['created_at']}",
        f"- **Started:** {inspection['started_at'] or 'Not started'}",
        f"- **Completed:** {inspection['completed_at'] or 'Not completed'}",
        "",
        "## Notes",
        "",
        inspection["notes"] or "No notes.",
        "",
    ]

    for title, key in (
        ("Assets", "assets"),
        ("Checklist", "checklist_items"),
        ("Findings", "findings"),
        ("Evidence", "evidence"),
    ):
        sections.extend([f"## {title}", ""])
        records = details[key]

        if not records:
            sections.extend([f"No {title.lower()} recorded.", ""])
            continue

        for record in records:
            item_title = record.get("title", record.get("name", "Item"))
            sections.append(f"### {item_title}")

            for field, value in record.items():
                if field not in ("id", "inspection_id"):
                    label = field.replace("_", " ").title()
                    sections.append(f"- **{label}:** {value or 'N/A'}")

            sections.append("")

    sections.extend([
        "---",
        "",
        (
            "*Educational management report. It does not constitute a formal "
            "technical inspection, certification, or legal compliance assessment.*"
        ),
        "",
    ])
    return "\n".join(sections)


def render_json(details: dict[str, Any]) -> str:
    """Render inspection details as formatted JSON."""
    return json.dumps(details, ensure_ascii=False, indent=2)