"""Validate a Design Walkthrough review record and print canonical JSON."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re


IDENTITY_FIELDS = ("project", "work", "id")
ENTRY_TEXT_FIELDS = {
    "requirements": ("revision",),
    "design": ("revision",),
    "scenarios": (),
    "decisions": ("decision", "rationale"),
    "risks": ("disposition",),
    "questions": ("question",),
    "verification": ("requirement",),
    "critique": ("source",),
}
ENTRY_OTHER_FIELDS = {"scenarios": ("result",), "questions": ("blocking",)}
REQUIRED_COVERAGE = {"requirements", "design", "scenarios"}
RECORD_FIELDS = {"v", "at", "state", *IDENTITY_FIELDS, *ENTRY_TEXT_FIELDS}
AUTHORITY_FIELDS = {"approval", "authorized_to_implement"}
TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]+)?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field.")
        result[key] = value
    return result


def valid_timestamp(value: object) -> bool:
    if not isinstance(value, str) or not TIMESTAMP.fullmatch(value):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def unknown_fields(record: dict[str, object], allowed: set[str], path: str = "") -> list[dict[str, str]]:
    unknown = record.keys() - allowed
    issues = [
        {"field": f"{path}.{key}" if path else key, "message": "Authority belongs in a separate record."}
        for key in sorted(unknown & AUTHORITY_FIELDS)
    ]
    if unknown - AUTHORITY_FIELDS:
        issues.append({"field": path or "record", "message": "Unsupported field."})
    return issues


def entry_issues(
    collection: str, path: str, entry: dict[str, object], completed: bool,
) -> list[dict[str, str]]:
    text_fields = ("id", *ENTRY_TEXT_FIELDS[collection])
    allowed = {*text_fields, *ENTRY_OTHER_FIELDS.get(collection, ())}
    issues = unknown_fields(entry, allowed, path)
    issues.extend(
        {"field": f"{path}.{field}", "message": "Expected a nonblank string."}
        for field in text_fields if not nonblank(entry.get(field))
    )

    if collection == "scenarios":
        result = entry.get("result")
        if result not in ("reviewed", "open"):
            issues.append({"field": f"{path}.result", "message": "Expected reviewed or open."})
        elif completed and result == "open":
            issues.append({"field": f"{path}.result", "message": "An open scenario requires an interim record."})
    elif collection == "questions":
        blocking = entry.get("blocking")
        if not isinstance(blocking, bool):
            issues.append({"field": f"{path}.blocking", "message": "Expected a JSON boolean."})
        elif completed and blocking:
            issues.append({"field": f"{path}.blocking", "message": "A blocking question requires an interim record."})
    return issues


def collection_issues(collection: str, entries: object, completed: bool) -> list[dict[str, str]]:
    if not isinstance(entries, list):
        return [{"field": collection, "message": "Expected an array."}]
    if collection in REQUIRED_COVERAGE and not entries:
        return [{"field": collection, "message": "Expected at least one entry."}]

    issues = []
    seen_ids = set()
    for index, entry in enumerate(entries):
        path = f"{collection}.{index}"
        if not isinstance(entry, dict):
            issues.append({"field": path, "message": "Expected an object."})
            continue
        issues.extend(entry_issues(collection, path, entry, completed))
        identifier = entry.get("id")
        if not isinstance(identifier, str):
            continue
        if identifier in seen_ids:
            issues.append({"field": f"{path}.id", "message": "Duplicate identifier in this array."})
        seen_ids.add(identifier)
    return issues


def record_issues(record: object) -> list[dict[str, str]]:
    if not isinstance(record, dict):
        return [{"field": "record", "message": "Expected a JSON object."}]

    issues = unknown_fields(record, RECORD_FIELDS)
    version = record.get("v")
    if type(version) is not int or version != 1:
        issues.append({"field": "v", "message": "Expected the JSON integer 1."})
    issues.extend(
        {"field": field, "message": "Expected a nonblank string."}
        for field in IDENTITY_FIELDS if not nonblank(record.get(field))
    )
    if not valid_timestamp(record.get("at")):
        issues.append({"field": "at", "message": "Expected a valid timestamp with a time zone offset."})

    state = record.get("state")
    if state not in ("interim", "completed"):
        issues.append({"field": "state", "message": "Expected interim or completed."})
    for collection in ENTRY_TEXT_FIELDS:
        issues.extend(collection_issues(collection, record.get(collection), state == "completed"))
    if not issues:
        requirement_ids = {entry["id"] for entry in record["requirements"]}
        for index, check in enumerate(record["verification"]):
            if check["requirement"] not in requirement_ids:
                issues.append({
                    "field": f"verification.{index}.requirement",
                    "message": "Expected a requirement ID declared in this record.",
                })
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("record", type=Path, help="UTF-8 JSON review record to read")
    args = parser.parse_args()

    try:
        record = json.loads(args.record.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except OSError:
        issues = [{"field": "record", "message": "Could not read the review record."}]
    except (ValueError, RecursionError):
        issues = [{"field": "record", "message": "Expected a UTF-8 JSON object with unique fields."}]
    else:
        issues = record_issues(record)

    if issues:
        print(json.dumps({"status": "invalid", "issues": issues}, sort_keys=True))
        return 2

    print(json.dumps(record, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
