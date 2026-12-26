"""Business logic for inspection lifecycle management."""

from typing import Any

from infosec_inspection_manager.models import (
    Inspection,
    InspectionStatus,
    utc_now,
)
from infosec_inspection_manager.repository import InspectionRepository


class InspectionService:
    """Validate and manage inspection operations."""

    def __init__(self, repository: InspectionRepository) -> None:
        self.repository = repository

    def create(self, inspection: Inspection) -> None:
        """Create a new inspection after validating required fields."""
        if not inspection.title.strip():
            raise ValueError("Inspection title cannot be empty")
        if not inspection.organization.strip():
            raise ValueError("Organization cannot be empty")
        if not inspection.scope.strip():
            raise ValueError("Inspection scope cannot be empty")
        self.repository.create_inspection(inspection)

    def start(self, inspection_id: str) -> None:
        """Start a planned inspection."""
        inspection = self._get(inspection_id)
        if inspection["status"] != InspectionStatus.PLANNED.value:
            raise ValueError("Only planned inspections can be started")
        self.repository.update_inspection_lifecycle(
            inspection_id,
            InspectionStatus.IN_PROGRESS.value,
            utc_now().isoformat(),
            None,
        )

    def complete(self, inspection_id: str) -> None:
        """Complete an active inspection."""
        inspection = self._get(inspection_id)
        if inspection["status"] != InspectionStatus.IN_PROGRESS.value:
            raise ValueError("Only active inspections can be completed")
        self.repository.update_inspection_lifecycle(
            inspection_id,
            InspectionStatus.COMPLETED.value,
            inspection["started_at"],
            utc_now().isoformat(),
        )

    def cancel(self, inspection_id: str) -> None:
        """Cancel a planned or active inspection."""
        inspection = self._get(inspection_id)
        if inspection["status"] not in (
            InspectionStatus.PLANNED.value,
            InspectionStatus.IN_PROGRESS.value,
        ):
            raise ValueError("Only planned or active inspections can be cancelled")
        self.repository.update_inspection_lifecycle(
            inspection_id,
            InspectionStatus.CANCELLED.value,
            inspection["started_at"],
            None,
        )

    def _get(self, inspection_id: str) -> dict[str, Any]:
        inspection = self.repository.get_inspection(inspection_id)
        if inspection is None:
            raise KeyError(f"Inspection not found: {inspection_id}")
        return inspection

