"""Command-line interface for the inspection manager."""

import argparse
import json
from pathlib import Path

from infosec_inspection_manager.database import Database
from infosec_inspection_manager.models import Inspection
from infosec_inspection_manager.reporting import render_json, render_markdown
from infosec_inspection_manager.repository import InspectionRepository
from infosec_inspection_manager.service import InspectionService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="inspection-manager",
        description="Offline information security inspection case manager.",
    )
    parser.add_argument(
        "--db",
        default="inspection_manager.db",
        help="SQLite database path (default: inspection_manager.db).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    create = subparsers.add_parser("create", help="Create an inspection.")
    create.add_argument("--title", required=True)
    create.add_argument("--organization", required=True)
    create.add_argument("--scope", required=True)
    create.add_argument("--notes", default="")

    subparsers.add_parser("list", help="List inspections.")

    show = subparsers.add_parser("show", help="Show inspection details.")
    show.add_argument("inspection_id")

    for command in ("start", "complete", "cancel"):
        action = subparsers.add_parser(
            command,
            help=f"{command.title()} an inspection.",
        )
        action.add_argument("inspection_id")

    report = subparsers.add_parser("report", help="Export an inspection report.")
    report.add_argument("inspection_id")
    report.add_argument("--format", choices=("md", "json"), default="md")
    report.add_argument("--output", required=True)

    return parser


def print_inspection(repository: InspectionRepository, inspection_id: str) -> None:
    """Print one inspection as JSON."""
    inspection = repository.get_inspection(inspection_id)
    if inspection is None:
        raise SystemExit(f"Inspection not found: {inspection_id}")
    print(json.dumps(inspection, ensure_ascii=False, indent=2))


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    repository = InspectionRepository(Database(Path(args.db)))
    service = InspectionService(repository)

    if args.command == "create":
        inspection = Inspection(
            title=args.title,
            organization=args.organization,
            scope=args.scope,
            notes=args.notes,
        )
        service.create(inspection)
        print_inspection(repository, inspection.id)
        return

    if args.command == "list":
        inspections = repository.list_inspections()
        if not inspections:
            print("No inspections found.")
            return
        for record in inspections:
            print(
                f"{record['id']} | {record['status']} | "
                f"{record['organization']} | {record['title']}"
            )
        return

    if args.command == "show":
        details = repository.get_inspection_details(args.inspection_id)
        if details is None:
            raise SystemExit(f"Inspection not found: {args.inspection_id}")
        print(render_json(details))
        return

    if args.command in ("start", "complete", "cancel"):
        if args.command == "start":
            service.start(args.inspection_id)
        elif args.command == "complete":
            service.complete(args.inspection_id)
        else:
            service.cancel(args.inspection_id)
        print_inspection(repository, args.inspection_id)
        return

    if args.command == "report":
        details = repository.get_inspection_details(args.inspection_id)
        if details is None:
            raise SystemExit(f"Inspection not found: {args.inspection_id}")

        content = (
            render_markdown(details)
            if args.format == "md"
            else render_json(details)
        )
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8")
        print(f"Report saved: {output.resolve()}")


if __name__ == "__main__":
    main()
