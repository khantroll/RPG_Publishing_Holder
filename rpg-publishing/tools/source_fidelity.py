"""Character-position and sentence-level source fidelity comparisons."""
from __future__ import annotations

import difflib
import re
from collections import Counter


def _normalize(value: str, whitespace: bool) -> str:
    return "".join(value.split()) if whitespace else value


def character_comparison(expected: str, actual: str, ignore_whitespace: bool = False) -> dict:
    left = _normalize(expected, ignore_whitespace)
    right = _normalize(actual, ignore_whitespace)
    if left == right:
        return {"passed": True, "expected_length": len(left), "actual_length": len(right)}
    offset = next(
        (index for index, (a, b) in enumerate(zip(left, right)) if a != b),
        min(len(left), len(right)),
    )
    return {
        "passed": False,
        "expected_length": len(left),
        "actual_length": len(right),
        "first_difference": offset,
        "expected_context": left[max(0, offset - 24):offset + 48],
        "actual_context": right[max(0, offset - 24):offset + 48],
    }


def sentences(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]


def sentence_comparison(expected: str, actual: str) -> dict:
    left, right = sentences(expected), sentences(actual)
    matcher = difflib.SequenceMatcher(a=left, b=right, autojunk=False)
    matched = sum(size for _, _, size in matcher.get_matching_blocks())
    missing = list((Counter(left) - Counter(right)).elements())
    extra = list((Counter(right) - Counter(left)).elements())
    return {
        "passed": left == right,
        "expected_sentences": len(left),
        "actual_sentences": len(right),
        "matched_sentences": matched,
        "missing_sentences": missing,
        "extra_sentences": extra,
        "order_changed": bool(left != right and not missing and not extra),
    }


def fidelity_report(expected: str, actual: str) -> dict:
    characters = character_comparison(expected, actual)
    sentence_level = sentence_comparison(expected, actual)
    return {
        "passed": characters["passed"] and sentence_level["passed"],
        "characters": characters,
        "sentences": sentence_level,
    }


def assert_fidelity(expected: str, actual: str) -> dict:
    report = fidelity_report(expected, actual)
    if not report["passed"]:
        raise ValueError(report)
    return report
