#!/usr/bin/env python3
"""Build a pipeline input CSV for the three manually supplied extra bills."""

from __future__ import annotations

import csv
from pathlib import Path


BILLS = [
    {
        "state": "AR",
        "bill_id": "AR H 1529",
        "year": "2025",
        "status_flags": "Enacted",
        "version_label": "Enacted",
        "title": "Deepfake Visual Material of a Sexual Nature",
        "source_url": "outputs/extra_bill_texts/AR_H_1529_current_text.txt",
    },
    {
        "state": "NY",
        "bill_id": "NY S 8828",
        "year": "2025",
        "status_flags": "Chaptered",
        "version_label": "Chaptered",
        "title": "Responsible AI Safety and Education (RAISE) Act",
        "source_url": "outputs/extra_bill_texts/NY_S_8828_current_text.txt",
    },
    {
        "state": "UT",
        "bill_id": "UT H 276",
        "year": "2026",
        "status_flags": "Enacted",
        "version_label": "Enacted",
        "title": "Artificial Intelligence Modifications",
        "source_url": "outputs/extra_bill_texts/UT_H_276_current_text.txt",
    },
]


def main() -> int:
    out = Path("outputs/extra_bills_input.csv")
    fieldnames = [
        "state",
        "bill_id",
        "year",
        "status_flags",
        "version_label",
        "title",
        "source_url",
        "bill_text",
    ]
    rows = []
    for bill in BILLS:
        row = dict(bill)
        row["bill_text"] = Path(row["source_url"]).read_text(encoding="utf-8")
        rows.append(row)

    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
