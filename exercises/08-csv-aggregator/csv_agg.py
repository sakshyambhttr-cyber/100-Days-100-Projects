"""Group-by aggregation over CSV text inputs."""

from __future__ import annotations

from collections import defaultdict
import csv
import io


def aggregate_sum_by(csv_text: str, group_col: str, value_col: str) -> dict[str, float]:
    """Sum numeric `value_col` grouped by `group_col`."""
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    totals: dict[str, float] = defaultdict(float)
    for row in reader:
        totals[row[group_col]] += float(row[value_col])
    return dict(totals)
