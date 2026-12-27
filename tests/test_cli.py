"""Integration tests for the command-line interface."""

import json
import sys
from pathlib import Path

import pytest

from infosec_inspection_manager.cli import main


def run_cli(monkeypatch: pytest.MonkeyPatch, *args: str) -> None:
    """Run the CLI with supplied arguments."""
    monkeypatch.setattr(sys, "argv", ["inspection-manager", *args])
    main()


def test_cli_inspection_lifecycle_and_report(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    database = tmp_path / "cli.db"
    report = tmp_path / "report.md"
    db_args = ("--db", str(database))

    run_cli(
        monkeypatch,
        *db_args,
        "create",
        "--title",
        "CLI integration test",
        "--organization",
        "Example organization",
        "--scope",
        "Test workstation",
    )
    inspection_id = json.loads(capsys.readouterr().out)["id"]

    run_cli(monkeypatch, *db_args, "start", inspection_id)
    started = json.loads(capsys.readouterr().out)
    assert started["status"] == "in_progress"

    run_cli(monkeypatch, *db_args, "complete", inspection_id)
    completed = json.loads(capsys.readouterr().out)
    assert completed["status"] == "completed"

    run_cli(monkeypatch, *db_args, "show", inspection_id)
    details = json.loads(capsys.readouterr().out)
    assert details["inspection"]["title"] == "CLI integration test"

    run_cli(
        monkeypatch,
        *db_args,
        "report",
        inspection_id,
        "--format",
        "md",
        "--output",
        str(report),
    )
    assert report.exists()
    assert "# CLI integration test" in report.read_text(encoding="utf-8")


def test_cli_list_empty_database(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run_cli(monkeypatch, "--db", str(tmp_path / "empty.db"), "list")
    assert capsys.readouterr().out.strip() == "No inspections found."



def test_cli_cancel_inspection(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    db_args = ("--db", str(tmp_path / "cancel.db"))
    run_cli(
        monkeypatch,
        *db_args,
        "create",
        "--title",
        "Cancellation test",
        "--organization",
        "Example organization",
        "--scope",
        "Test workstation",
    )
    inspection_id = json.loads(capsys.readouterr().out)["id"]

    run_cli(monkeypatch, *db_args, "cancel", inspection_id)
    cancelled = json.loads(capsys.readouterr().out)
    assert cancelled["status"] == "cancelled"


def test_cli_json_report(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    db_args = ("--db", str(tmp_path / "json.db"))
    report = tmp_path / "nested" / "report.json"
    run_cli(
        monkeypatch,
        *db_args,
        "create",
        "--title",
        "JSON report test",
        "--organization",
        "Example organization",
        "--scope",
        "Test workstation",
    )
    inspection_id = json.loads(capsys.readouterr().out)["id"]

    run_cli(
        monkeypatch,
        *db_args,
        "report",
        inspection_id,
        "--format",
        "json",
        "--output",
        str(report),
    )
    assert report.exists()
    exported = json.loads(report.read_text(encoding="utf-8"))
    assert exported["inspection"]["title"] == "JSON report test"


def test_cli_start_unknown_inspection(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(KeyError, match="Inspection not found"):
        run_cli(
            monkeypatch,
            "--db",
            str(tmp_path / "missing.db"),
            "start",
            "missing-id",
        )
