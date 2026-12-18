"""Slice-aware transcript benchmark reporting for low-resource languages."""
from __future__ import annotations

from collections import defaultdict

from project_53_ethiopian_asr_finetune.speech import (
    word_error_counts,
    character_error_counts,
    word_error_rate,
    character_error_rate,
    normalize_text,
)

SUPPORTED_LANGUAGES = {"am", "om", "ti"}


def _ratio(errors: int, units: int) -> float:
    if units == 0:
        raise ValueError("reference text must contain at least one scoring unit")
    return errors / units


def evaluate_slices(cases: list[dict]) -> dict:
    if not isinstance(cases, list) or not cases:
        raise ValueError("benchmark cases are required")

    groups = defaultdict(list)
    normalized_cases = []
    for index, row in enumerate(cases):
        if not isinstance(row, dict):
            raise ValueError(f"case[{index}] must be an object")
        for key in ("language", "dialect", "condition", "reference", "hypothesis"):
            if key not in row:
                raise ValueError(f"case[{index}] missing {key}")
        for key in ("language", "dialect", "condition", "reference", "hypothesis"):
            if not isinstance(row[key], str):
                raise ValueError(f"case[{index}] {key} must be a string")
        language = row["language"].strip().lower()
        dialect = row["dialect"].strip()
        condition = row["condition"].strip()
        reference = normalize_text(row["reference"])
        hypothesis = normalize_text(row["hypothesis"])
        if language not in SUPPORTED_LANGUAGES:
            raise ValueError(f"unsupported language: {language}")
        if not dialect or not condition:
            raise ValueError(f"case[{index}] dialect and condition must be non-empty")
        if not reference:
            raise ValueError(f"case[{index}] reference must contain scoring text")
        normalized = {
            **row,
            "language": language,
            "dialect": dialect,
            "condition": condition,
            "reference": reference,
            "hypothesis": hypothesis,
        }
        normalized_cases.append(normalized)
        groups[(language, dialect, condition)].append(normalized)

    slices = []
    for (language, dialect, condition), rows in sorted(groups.items()):
        word_errors = word_units = char_errors = char_units = 0
        for row in rows:
            errors, units = word_error_counts(row["reference"], row["hypothesis"])
            word_errors += errors
            word_units += units
            errors, units = character_error_counts(row["reference"], row["hypothesis"])
            char_errors += errors
            char_units += units

        slices.append({
            "language": language,
            "dialect": dialect,
            "condition": condition,
            "utterances": len(rows),
            "wer": round(_ratio(word_errors, word_units), 6),
            "cer": round(_ratio(char_errors, char_units), 6),
            "macro_utterance_wer": round(
                sum(word_error_rate(x["reference"], x["hypothesis"]) for x in rows) / len(rows), 6
            ),
            "macro_utterance_cer": round(
                sum(character_error_rate(x["reference"], x["hypothesis"]) for x in rows) / len(rows), 6
            ),
            "reference_words": word_units,
            "word_edits": word_errors,
            "reference_characters": char_units,
            "character_edits": char_errors,
            "aggregation": "corpus_micro; macro_utterance_wer_and_cer_also_reported",
        })

    return {
        "slices": slices,
        "utterances": len(normalized_cases),
        "benchmark_status": (
            "synthetic_text_fixture"
            if all(x.get("data_status") == "synthetic" for x in normalized_cases)
            else "user_supplied_text_requires_provenance_review"
        ),
        "audio_model_evaluated": False,
        "research_publication": False,
        "limitations": [
            "WER/CER are computed on supplied text pairs, not audio waveforms or ASR model outputs.",
            "An empty reference is rejected because the metric denominator would be undefined.",
            "No confidence intervals, speaker-disjoint corpus or clinical validation is provided.",
        ],
    }
