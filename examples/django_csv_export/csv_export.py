"""Small, dependency-free CSV export helpers suitable for Django views."""

from __future__ import annotations

import csv
from io import StringIO
from collections.abc import Iterable, Mapping, Sequence
from typing import Any


_FORMULA_PREFIXES = ("=", "+", "-", "@")


def _safe_cell(value: Any) -> Any:
    """Prefix spreadsheet formula-like text so it is treated as plain text."""
    if not isinstance(value, str):
        return value

    probe = value.lstrip()
    if probe.startswith(_FORMULA_PREFIXES):
        return "'" + value
    return value


def build_csv(
    rows: Iterable[Mapping[str, Any]],
    fieldnames: Sequence[str],
    *,
    excel_safe: bool = True,
) -> str:
    """Return rows as CSV text using an explicit, stable column order.

    Extra row keys raise ValueError via DictWriter's extrasaction setting.
    Missing keys are written as empty cells. Formula protection is enabled
    by default for exports intended to be opened in spreadsheet software.
    """
    if not fieldnames:
        raise ValueError("fieldnames must contain at least one column")
    if len(set(fieldnames)) != len(fieldnames):
        raise ValueError("fieldnames must not contain duplicates")
    if any(not isinstance(name, str) or not name for name in fieldnames):
        raise ValueError("fieldnames must be non-empty strings")

    output = StringIO(newline="")
    writer = csv.DictWriter(
        output,
        fieldnames=list(fieldnames),
        extrasaction="raise",
        lineterminator="\\r\\n",
    )
    writer.writeheader()

    for row in rows:
        if excel_safe:
            row = {key: _safe_cell(value) for key, value in row.items()}
        writer.writerow(row)

    return output.getvalue()
