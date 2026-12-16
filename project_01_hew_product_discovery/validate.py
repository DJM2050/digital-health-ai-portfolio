"""Validate the Project 01 product requirement register.

Uses only the Python standard library. This validates register structure and
traceability; it does not validate clinical correctness or stakeholder approval.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VALID_PRIORITIES = {"Must", "Should", "Could"}
REQUIRED_FIELDS = {
    "id", "statement", "priority", "acceptance", "planned_project", "domain"
}


def validate_register(payload: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(payload, dict):
        return ["Register root must be a JSON object."]
    if payload.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'.")
    if payload.get("data_classification") != "synthetic":
        errors.append("data_classification must be 'synthetic'.")
    requirements = payload.get("requirements")
    if not isinstance(requirements, list) or not requirements:
        return errors + ["requirements must be a non-empty array."]

    seen: set[str] = set()
    for index, requirement in enumerate(requirements):
        prefix = f"requirements[{index}]"
        if not isinstance(requirement, dict):
            errors.append(f"{prefix} must be an object.")
            continue
        missing = sorted(REQUIRED_FIELDS - requirement.keys())
        if missing:
            errors.append(f"{prefix} missing fields: {', '.join(missing)}.")
            continue
        identifier = requirement["id"]
        if not isinstance(identifier, str) or not identifier.startswith("PR-"):
            errors.append(f"{prefix}.id must use the PR- prefix.")
        elif identifier in seen:
            errors.append(f"Duplicate requirement ID: {identifier}.")
        else:
            seen.add(identifier)
        for field in ("statement", "acceptance", "planned_project", "domain"):
            if not isinstance(requirement[field], str) or not requirement[field].strip():
                errors.append(f"{prefix}.{field} must be a non-empty string.")
        if requirement["priority"] not in VALID_PRIORITIES:
            errors.append(f"{prefix}.priority must be one of {sorted(VALID_PRIORITIES)}.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).with_name("requirements.json"),
        help="Path to the JSON requirement register.",
    )
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors = validate_register(payload)
    if errors:
        print("Requirement register validation: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    count = len(payload["requirements"])
    print(f"Requirement register validation: PASSED ({count} requirements)")
    print("Scope: structure and traceability metadata only; no clinical validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
