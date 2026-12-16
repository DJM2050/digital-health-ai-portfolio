"""Small, explicit terminology crosswalk for synthetic demonstrations.

This is not a national terminology service or a complete LOINC catalogue.
Unknown local codes remain unmapped; no fuzzy or inferred mappings are made.
"""
from __future__ import annotations

from typing import Any

# Deliberately narrow examples for common observations.
# Keys are synthetic local codes; targets are published LOINC identifiers.
CROSSWALK: dict[str, dict[str, str]] = {
    "SYNTH-WEIGHT": {"system": "http://loinc.org", "code": "29463-7", "display": "Body weight"},
    "SYNTH-HEIGHT": {"system": "http://loinc.org", "code": "8302-2", "display": "Body height"},
    "SYNTH-SBP": {"system": "http://loinc.org", "code": "8480-6", "display": "Systolic blood pressure"},
    "SYNTH-DBP": {"system": "http://loinc.org", "code": "8462-4", "display": "Diastolic blood pressure"},
}


def map_local_code(local_code: str) -> dict[str, Any]:
    """Return an exact, reviewable mapping or an explicit unmapped result."""
    if not isinstance(local_code, str) or not local_code.strip():
        return {"mapped": False, "reason": "EMPTY_LOCAL_CODE"}
    target = CROSSWALK.get(local_code.strip())
    if target is None:
        return {"mapped": False, "local_code": local_code, "reason": "NO_EXACT_MAPPING"}
    return {
        "mapped": True,
        "local_code": local_code.strip(),
        "target": dict(target),
        "mapping_status": "DEMONSTRATION_MAPPING_REQUIRES_LOCAL_CLINICAL_REVIEW",
    }
