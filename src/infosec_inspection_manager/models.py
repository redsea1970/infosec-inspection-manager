"""Core domain models for information security inspections."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import uuid4


def new_id() -> str:
    """Return a unique identifier."""
    return str(uuid4())


def utc_now() -> datetime:
    """Return the current UTC time."""
    return datetime.now(UTC)


class InspectionStatus(StrEnum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class FindingSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FindingStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    ACCEPTED = "accepted"


@dataclass(slots=True)
class Inspection:
    title: str
    organization: str
    scope: str
    id: str = field(default_factory=new_id)
    status: InspectionStatus = InspectionStatus.PLANNED
    created_at: datetime = field(default_factory=utc_now)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    notes: str = ""


@dataclass(slots=True)
class Asset:
    inspection_id: str
    name: str
    asset_type: str
    id: str = field(default_factory=new_id)
    inventory_number: str = ""
    manufacturer: str = ""
    model: str = ""
    location: str = ""
    description: str = ""


@dataclass(slots=True)
class ChecklistItem:
    inspection_id: str
    title: str
    id: str = field(default_factory=new_id)
    description: str = ""
    result: str = "not_checked"
    notes: str = ""


@dataclass(slots=True)
class Finding:
    inspection_id: str
    title: str
    description: str
    severity: FindingSeverity
    id: str = field(default_factory=new_id)
    status: FindingStatus = FindingStatus.OPEN
    recommendation: str = ""
    created_at: datetime = field(default_factory=utc_now)


@dataclass(slots=True)
class Evidence:
    inspection_id: str
    title: str
    evidence_type: str
    id: str = field(default_factory=new_id)
    file_path: str = ""
    description: str = ""
    collected_at: datetime = field(default_factory=utc_now)
