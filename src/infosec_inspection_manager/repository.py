"""Repository for inspection data access."""

from typing import Any

from infosec_inspection_manager.database import Database
from infosec_inspection_manager.models import (
    Asset,
    ChecklistItem,
    Evidence,
    Finding,
    Inspection,
)


class InspectionRepository:
    """Persist and retrieve inspection records."""

    def __init__(self, database: Database) -> None:
        self.database = database
        self.database.initialize()

    def create_inspection(self, item: Inspection) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO inspections (
                    id, title, organization, scope, status,
                    created_at, started_at, completed_at, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.id,
                    item.title,
                    item.organization,
                    item.scope,
                    item.status.value,
                    item.created_at.isoformat(),
                    item.started_at.isoformat() if item.started_at else None,
                    item.completed_at.isoformat() if item.completed_at else None,
                    item.notes,
                ),
            )

    def list_inspections(self) -> list[dict[str, Any]]:
        with self.database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM inspections ORDER BY created_at DESC"
            ).fetchall()
            return [dict(row) for row in rows]

    def get_inspection(self, inspection_id: str) -> dict[str, Any] | None:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM inspections WHERE id = ?",
                (inspection_id,),
            ).fetchone()
            return dict(row) if row else None

    def add_asset(self, item: Asset) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO assets (
                    id, inspection_id, name, asset_type, inventory_number,
                    manufacturer, model, location, description
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.id, item.inspection_id, item.name, item.asset_type,
                    item.inventory_number, item.manufacturer, item.model,
                    item.location, item.description,
                ),
            )

    def add_checklist_item(self, item: ChecklistItem) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO checklist_items (
                    id, inspection_id, title, description, result, notes
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    item.id, item.inspection_id, item.title,
                    item.description, item.result, item.notes,
                ),
            )

    def add_finding(self, item: Finding) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO findings (
                    id, inspection_id, title, description, severity,
                    status, recommendation, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.id, item.inspection_id, item.title, item.description,
                    item.severity.value, item.status.value,
                    item.recommendation, item.created_at.isoformat(),
                ),
            )

    def add_evidence(self, item: Evidence) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO evidence (
                    id, inspection_id, title, evidence_type,
                    file_path, description, collected_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.id, item.inspection_id, item.title,
                    item.evidence_type, item.file_path,
                    item.description, item.collected_at.isoformat(),
                ),
            )

    def inspection_summary(self, inspection_id: str) -> dict[str, int]:
        tables = ("assets", "checklist_items", "findings", "evidence")
        summary: dict[str, int] = {}
        with self.database.connect() as connection:
            for table in tables:
                row = connection.execute(
                    f"SELECT COUNT(*) AS total FROM {table} WHERE inspection_id = ?",
                    (inspection_id,),
                ).fetchone()
                summary[table] = int(row["total"])
        return summary
    def update_inspection_lifecycle(
        self,
        inspection_id: str,
        status: str,
        started_at: str | None,
        completed_at: str | None,
    ) -> None:
        """Update inspection status and lifecycle timestamps."""
        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                UPDATE inspections
                SET status = ?, started_at = ?, completed_at = ?
                WHERE id = ?
                """,
                (status, started_at, completed_at, inspection_id),
            )
            if cursor.rowcount == 0:
                raise KeyError(f"Inspection not found: {inspection_id}")



    def get_inspection_details(
        self,
        inspection_id: str,
    ) -> dict[str, Any] | None:
        """Return an inspection with all related records."""
        tables = ("assets", "checklist_items", "findings", "evidence")

        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM inspections WHERE id = ?",
                (inspection_id,),
            ).fetchone()

            if row is None:
                return None

            details: dict[str, Any] = {"inspection": dict(row)}

            for table in tables:
                records = connection.execute(
                    f"SELECT * FROM {table} WHERE inspection_id = ?",
                    (inspection_id,),
                ).fetchall()
                details[table] = [dict(record) for record in records]

            return details