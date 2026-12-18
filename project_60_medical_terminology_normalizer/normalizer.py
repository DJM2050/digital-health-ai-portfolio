"""Unicode-safe, exact-match terminology normalization with ambiguity handling."""
from __future__ import annotations

import unicodedata
from collections import defaultdict
from typing import Any


def normalize_surface(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("terminology surface must be a string")
    return " ".join(unicodedata.normalize("NFC", value).strip().split()).casefold()


class TerminologyNormalizer:
    def __init__(self, entries: list[dict] | None = None):
        self._aliases: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
        for index, entry in enumerate(entries or []):
            if not isinstance(entry, dict):
                raise ValueError(f"entry[{index}] must be an object")
            if entry.get("approval_status") != "approved":
                continue
            required = ("alias", "concept_id", "display", "mapping_version", "source_reference")
            if any(not isinstance(entry.get(field), str) or not entry[field].strip()
                   for field in required):
                raise ValueError(f"approved entry[{index}] is missing required mapping metadata")
            key = normalize_surface(entry["alias"])
            if not key:
                raise ValueError(f"approved entry[{index}] has an empty normalized alias")
            concept_id = entry["concept_id"].strip()
            if concept_id in self._aliases[key]:
                raise ValueError(f"duplicate approved alias/concept mapping at entry[{index}]")
            self._aliases[key][concept_id] = dict(entry)

    def resolve(self, surface: str) -> dict:
        key = normalize_surface(surface)
        if not key:
            return {"status": "unmapped", "reason": "empty_surface", "concept_ids": []}
        matches = self._aliases.get(key, {})
        ids = sorted(matches)
        if len(ids) == 1:
            entry = matches[ids[0]]
            return {
                "status": "exact",
                "concept_id": ids[0],
                "display": entry["display"],
                "mapping_version": entry["mapping_version"],
                "provenance": entry["source_reference"],
            }
        if len(ids) > 1:
            return {"status": "ambiguous", "concept_ids": ids, "human_review_required": True}
        return {"status": "unmapped", "concept_ids": [], "human_review_required": True}

    def add_reviewed_alias(
        self, alias: str, concept_id: str, display: str, reviewer_id: str,
        source_reference: str, mapping_version: str, approved: bool = False,
    ) -> dict:
        fields = (alias, concept_id, display, reviewer_id, source_reference, mapping_version)
        if any(not isinstance(value, str) or not value.strip() for value in fields):
            raise ValueError("alias, concept, reviewer, provenance and version are required")
        if type(approved) is not bool:
            raise ValueError("approved must be a boolean")
        key = normalize_surface(alias)
        if not key:
            raise ValueError("alias must contain a normalized term")
        if not approved:
            return {"status": "pending_review", "stored": False}
        if concept_id in self._aliases[key]:
            raise ValueError("alias/concept mapping already exists; use a governed version change")
        self._aliases[key][concept_id] = {
            "alias": alias,
            "concept_id": concept_id,
            "display": display,
            "reviewer_id": reviewer_id,
            "source_reference": source_reference,
            "mapping_version": mapping_version,
            "approval_status": "approved",
        }
        return {"status": "approved", "stored": True}
