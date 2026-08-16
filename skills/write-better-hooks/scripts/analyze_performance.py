#!/usr/bin/env python3
"""Aggregate a hook-performance CSV and calculate qualified-funnel metrics.

The input may use the schema in assets/content-performance-schema.csv. Missing
numeric fields are treated as zero; malformed numeric values fail loudly.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Iterable, Mapping, Sequence

COUNT_FIELDS = (
    "impressions", "reach", "spend", "clicks", "profile_visits", "stops_or_stayed",
    "engaged_views", "views_3s", "views_6s", "views_30s", "completions", "saves",
    "shares", "comments", "qualified_actions", "activations", "purchases", "revenue",
    "refunds", "churn_events", "negative_feedback", "unfollows",
)


def _number(row: Mapping[str, str], field: str) -> float:
    value = (row.get(field) or "").strip().replace(",", "")
    if not value:
        return 0.0
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"Invalid numeric value for {field}: {value!r}") from exc


def _safe_div(numerator: float, denominator: float) -> float | None:
    return numerator / denominator if denominator else None


def aggregate(rows: Iterable[Mapping[str, str]], group_by: Sequence[str]) -> list[dict[str, object]]:
    groups: dict[tuple[str, ...], dict[str, float]] = defaultdict(lambda: {field: 0.0 for field in COUNT_FIELDS})
    durations: dict[tuple[str, ...], tuple[float, float]] = defaultdict(lambda: (0.0, 0.0))

    for row in rows:
        key = tuple((row.get(field) or "(blank)").strip() or "(blank)" for field in group_by)
        bucket = groups[key]
        for field in COUNT_FIELDS:
            bucket[field] += _number(row, field)

        avd = _number(row, "avg_view_duration_seconds")
        engaged = _number(row, "engaged_views")
        weighted_sum, weight = durations[key]
        durations[key] = (weighted_sum + avd * engaged, weight + engaged)

    output: list[dict[str, object]] = []
    for key, values in groups.items():
        record: dict[str, object] = {field: value for field, value in zip(group_by, key)}
        record.update({field: _round_count(values[field]) for field in COUNT_FIELDS})
        impressions = values["impressions"]
        clicks = values["clicks"]
        stops = values["stops_or_stayed"]
        engaged = values["engaged_views"]
        purchases = values["purchases"]
        qualified = values["qualified_actions"]

        record["select_or_stop_rate"] = _round_rate(_safe_div(stops, impressions))
        record["ctr"] = _round_rate(_safe_div(clicks, impressions))
        record["qualified_action_rate"] = _round_rate(_safe_div(qualified, impressions))
        record["qualified_actions_per_1000_impressions"] = _round_metric(_safe_div(qualified * 1000, impressions))
        record["qualified_actions_per_click"] = _round_rate(_safe_div(qualified, clicks))
        record["revenue_per_1000_impressions"] = _round_metric(_safe_div(values["revenue"] * 1000, impressions))
        record["refund_rate"] = _round_rate(_safe_div(values["refunds"], purchases))
        record["negative_feedback_rate"] = _round_rate(_safe_div(values["negative_feedback"], impressions))
        weighted_sum, weight = durations[key]
        record["weighted_avg_view_duration_seconds"] = round(weighted_sum / weight, 3) if weight else None
        output.append(record)

    return sorted(output, key=lambda item: tuple(str(item[field]) for field in group_by))


def _round_count(value: float) -> int | float:
    return int(value) if value.is_integer() else round(value, 4)


def _round_rate(value: float | None) -> float | None:
    return round(value, 6) if value is not None else None


def _round_metric(value: float | None) -> float | None:
    return round(value, 4) if value is not None else None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv")
    parser.add_argument("--group-by", default="platform,disclosure_mode", help="Comma-separated fields.")
    parser.add_argument("--output", help="Write CSV or JSON according to extension.")
    parser.add_argument("--json", action="store_true", dest="as_json")
    return parser


def _write_csv(path: Path, records: list[dict[str, object]]) -> None:
    if not records:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = Path(args.input_csv)
    try:
        with path.open("r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
    except FileNotFoundError as exc:
        raise SystemExit(f"File not found: {path}") from exc

    group_by = [field.strip() for field in args.group_by.split(",") if field.strip()]
    if not group_by:
        raise SystemExit("--group-by must contain at least one field")
    try:
        records = aggregate(rows, group_by)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    if args.output:
        output = Path(args.output)
        if output.suffix.lower() == ".json":
            output.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        else:
            _write_csv(output, records)
    elif args.as_json:
        print(json.dumps(records, ensure_ascii=False, indent=2))
    else:
        if not records:
            print("No data rows.")
        else:
            fields = list(records[0].keys())
            writer = csv.DictWriter(__import__("sys").stdout, fieldnames=fields)
            writer.writeheader()
            writer.writerows(records)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
