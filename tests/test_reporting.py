"""Tests for inspection report rendering."""
import json
from typing import Any

from infosec_inspection_manager.reporting import render_json, render_markdown


def sample_details() -> dict[str, Any]:
    return {
        "inspection": {
            "title": "Workstation review",
            "organization": "Example Org",
            "scope": "Office workstation",
            "status": "completed",
            "created_at": "2026-12-26",
            "started_at": "2026-12-26",
            "completed_at": "2026-12-26",
            "notes": "Initial review",
        },
        "assets": [
            {
                "id": "asset-1",
                "inspection_id": "inspection-1",
                "name": "Office PC",
                "asset_type": "workstation",
                "manufacturer": "Example",
            }
        ],
        "checklist_items": [
            {
                "id": "check-1",
                "inspection_id": "inspection-1",
                "title": "Disk encryption",
                "result": "passed",
            }
        ],
        "findings": [],
        "evidence": [],
    }


def test_render_markdown_contains_inspection_and_records() -> None:
    report = render_markdown(sample_details())

    assert "# Workstation review" in report
    assert "Example Org" in report
    assert "## Assets" in report
    assert "### Office PC" in report
    assert "## Checklist" in report
    assert "### Disk encryption" in report
    assert "No findings recorded." in report
    assert "No evidence recorded." in report
    assert "does not constitute a formal" in report


def test_render_json_returns_valid_json() -> None:
    details = sample_details()

    result = json.loads(render_json(details))

    assert result == details


def test_render_markdown_handles_empty_sections() -> None:
    details = sample_details()
    details["assets"] = []
    details["checklist_items"] = []

    report = render_markdown(details)

    assert "No assets recorded." in report
    assert "No checklist recorded." in report