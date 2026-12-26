"""Tests for inspection management."""

import sqlite3
from pathlib import Path
from typing import Any

import pytest

from infosec_inspection_manager.database import Database
from infosec_inspection_manager.models import Asset, Inspection, InspectionStatus
from infosec_inspection_manager.repository import InspectionRepository
from infosec_inspection_manager.service import InspectionService


@pytest.fixture
def service(tmp_path: Path) -> tuple[InspectionService, InspectionRepository]:
    repository = InspectionRepository(Database(tmp_path / "test.db"))
    return InspectionService(repository), repository


def get_inspection_data(
    repository: InspectionRepository,
    inspection_id: str,
) -> dict[str, Any]:
    result = repository.get_inspection(inspection_id)
    assert result is not None
    return result


def test_inspection_lifecycle(
    service: tuple[InspectionService, InspectionRepository],
) -> None:
    manager, repository = service
    inspection = Inspection(
        title="Network security inspection",
        organization="Example Organization",
        scope="Internal network",
    )

    manager.create(inspection)
    assert get_inspection_data(repository, inspection.id)["status"] == "planned"

    manager.start(inspection.id)
    active = get_inspection_data(repository, inspection.id)
    assert active["status"] == "in_progress"
    assert active["started_at"] is not None

    manager.complete(inspection.id)
    completed = get_inspection_data(repository, inspection.id)
    assert completed["status"] == "completed"
    assert completed["completed_at"] is not None


def test_cannot_start_completed_inspection(
    service: tuple[InspectionService, InspectionRepository],
) -> None:
    manager, _ = service
    inspection = Inspection("Inspection", "Organization", "Scope")
    manager.create(inspection)
    manager.start(inspection.id)
    manager.complete(inspection.id)

    with pytest.raises(ValueError, match="Only planned"):
        manager.start(inspection.id)


def test_cancel_planned_inspection(
    service: tuple[InspectionService, InspectionRepository],
) -> None:
    manager, repository = service
    inspection = Inspection("Inspection", "Organization", "Scope")
    manager.create(inspection)
    manager.cancel(inspection.id)

    assert get_inspection_data(repository, inspection.id)["status"] == "cancelled"


def test_empty_title_is_rejected(
    service: tuple[InspectionService, InspectionRepository],
) -> None:
    manager, _ = service
    inspection = Inspection("", "Organization", "Scope")

    with pytest.raises(ValueError, match="title"):
        manager.create(inspection)


def test_unknown_inspection_is_rejected(
    service: tuple[InspectionService, InspectionRepository],
) -> None:
    manager, _ = service

    with pytest.raises(KeyError, match="Inspection not found"):
        manager.start("missing-id")


def test_asset_requires_existing_inspection(
    service: tuple[InspectionService, InspectionRepository],
) -> None:
    _, repository = service
    asset = Asset(
        inspection_id="missing-id",
        name="Server",
        asset_type="server",
    )

    with pytest.raises(sqlite3.IntegrityError):
        repository.add_asset(asset)


def test_inspection_summary(
    service: tuple[InspectionService, InspectionRepository],
) -> None:
    manager, repository = service
    inspection = Inspection("Inspection", "Organization", "Scope")
    manager.create(inspection)

    repository.add_asset(
        Asset(
            inspection_id=inspection.id,
            name="Server",
            asset_type="server",
        )
    )

    assert repository.inspection_summary(inspection.id) == {
        "assets": 1,
        "checklist_items": 0,
        "findings": 0,
        "evidence": 0,
    }


def test_cancel_active_inspection(
    service: tuple[InspectionService, InspectionRepository],
) -> None:
    manager, repository = service
    inspection = Inspection("Inspection", "Organization", "Scope")
    manager.create(inspection)
    manager.start(inspection.id)
    manager.cancel(inspection.id)

    cancelled = get_inspection_data(repository, inspection.id)
    assert cancelled["status"] == InspectionStatus.CANCELLED.value
    assert cancelled["started_at"] is not None
