"""Read fields from a Sri Lankan vehicle CR book using PaddleOCR text positions.

Pure Python (no OCR engine or Streamlit), so it can be unit-tested.
An OCR line is (box, (text, confidence)); box is four [x, y] corner points.
"""
from __future__ import annotations

from difflib import SequenceMatcher
from typing import Dict, List, Optional, Sequence, Union

# (label, where the value is, which value(s) on that side)
FIELDS = [
    ("Registration No.", "next_line", 0),
    ("Chassis No.", "next_line", 1),
    ("Current Owner/Address/ID.No.", "next_line", [0, 1]),
    ("Conditions/Special Notes", "next_line", 0),
    ("Absolute Owner", "next_line", [0, 1, 2]),
    ("Engine No", "next_line", 0),
    ("Cylinder Capacity (cc)", "next_line", 1),
    ("Class of Vehicle", "next_line", 0),
    ("Taxation Class", "next_line", 1),
    ("Status when Registered", "next_line", 0),
    ("Make", "next_line", 0),
    ("Model", "next_line", 1),
    ("Wheel Base", "next_line", 0),
    ("Type of Body", "next_line", 0),
]
LABELS = [name for name, _, _ in FIELDS]


def partial_ratio(a: str, b: str) -> int:
    """Fuzzy score 0-100: uses fuzzywuzzy when installed, otherwise difflib."""
    try:
        from fuzzywuzzy import fuzz

        return fuzz.partial_ratio(a, b)
    except ImportError:
        pass
    short, long_ = sorted((a.lower(), b.lower()), key=len)
    if not short:
        return 0
    best = 0.0
    for i in range(max(1, len(long_) - len(short) + 1)):
        best = max(best, SequenceMatcher(None, short, long_[i:i + len(short)]).ratio())
    return round(best * 100)


def _mid_y(box) -> float:
    return (box[0][1] + box[3][1]) / 2


def extract_key_value(
    ocr_results: Sequence,
    key_name: str,
    line_param: str,
    value_index: Union[int, List[int]],
    fuzz_score_threshold: int = 80,
    threshold: float = 10,
):
    """Find the label, then return the value(s) on the same line or the lines below it.

    For a list of indexes, returns a list that skips positions that don't exist
    (the old code returned None items there, and joining them crashed the app).
    """
    rows = sorted(((_mid_y(box), text) for box, (text, _conf) in ocr_results), key=lambda r: r[0])
    key_y = next((y for y, text in rows if partial_ratio(key_name.replace(" ", ""), text) >= fuzz_score_threshold), None)
    if key_y is None:
        return [] if isinstance(value_index, list) else None

    if line_param == "same_line":
        values = [t for y, t in rows if abs(y - key_y) <= threshold]
    else:
        values = [t for y, t in rows if y > key_y + threshold]

    if isinstance(value_index, list):
        return [values[i] for i in value_index if 0 <= i < len(values)]
    return values[value_index] if 0 <= value_index < len(values) else None


def extract_details(ocr_results: Optional[Sequence]) -> Dict[str, str]:
    """All CR book fields as text ('' when not found; multi-line values joined by newlines)."""
    details = {}
    for name, where, index in FIELDS:
        value = extract_key_value(ocr_results or [], name, where, index)
        details[name] = "\n".join(value) if isinstance(value, list) else (value or "")
    return details
