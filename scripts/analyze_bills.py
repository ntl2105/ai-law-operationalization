#!/usr/bin/env python3
"""Fetch bill text and analyze it with the OpenAI API.

Examples:
  python scripts/analyze_bills.py --input multistate_ca_2026_ai_legislation_raw.csv --where "to_review=yes" --limit 3
  python scripts/analyze_bills.py --google-sheet-id 1tjQDPiAxM6SPDQij9LtnwcguKe2t6rAz7jbp4J1fBis --gid 1403635490 --limit 1
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from openai import OpenAI


DEFAULT_MODEL = "gpt-5.2"
DEFAULT_PROMPT = Path("prompts/bill_operationalization_prompt.md")
DEFAULT_OUTPUT_DIR = Path("outputs/bill_analyses")
TEXT_COLUMN_CANDIDATES = (
    "bill_text",
    "full_text",
    "statutory_text",
    "text",
)
URL_COLUMN_CANDIDATES = (
    "bill_text_url",
    "text_url",
    "source_url",
    "leginfo_url",
    "url",
)


def load_dotenv(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


@dataclass
class BillInput:
    row_number: int
    row: dict[str, str]
    bill_id: str
    year: int | None
    source_url: str | None
    bill_text: str | None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", help="Local CSV file with bill rows.")
    source.add_argument("--google-sheet-id", help="Google Sheet ID to fetch as CSV.")
    parser.add_argument("--gid", default="1403635490", help="Google Sheet tab gid.")
    parser.add_argument("--prompt-file", type=Path, default=DEFAULT_PROMPT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--limit", type=int, help="Maximum matching rows to analyze.")
    parser.add_argument(
        "--where",
        action="append",
        default=[],
        help="Filter rows as column=value. Can be repeated.",
    )
    parser.add_argument(
        "--bill-id",
        action="append",
        default=[],
        help="Analyze only matching bill_id values. Can be repeated.",
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=0.0,
        help="Seconds to sleep between API calls.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch/resolve bill text but do not call the OpenAI API.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Re-run rows that already have analysis JSON outputs.",
    )
    return parser.parse_args()


def read_rows(args: argparse.Namespace) -> list[dict[str, str]]:
    if args.input:
        with open(args.input, newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    url = (
        "https://docs.google.com/spreadsheets/d/"
        f"{args.google_sheet_id}/export?format=csv&gid={urllib.parse.quote(str(args.gid))}"
    )
    try:
        content = fetch_url(url)
    except RuntimeError as exc:
        if "HTTP 401" in str(exc) or "HTTP 403" in str(exc):
            raise RuntimeError(
                "Google Sheets CSV export is not publicly accessible. "
                "Export the tab to CSV and pass it with --input, or make the sheet "
                "available to anyone with the link before using --google-sheet-id."
            ) from exc
        raise
    return list(csv.DictReader(content.splitlines()))


def row_matches(row: dict[str, str], args: argparse.Namespace) -> bool:
    if args.bill_id:
        wanted = {normalize_space(v).lower() for v in args.bill_id}
        if normalize_space(row.get("bill_id", row.get("bill", ""))).lower() not in wanted:
            return False

    for expr in args.where:
        if "=" not in expr:
            raise ValueError(f"--where must be column=value, got {expr!r}")
        key, expected = expr.split("=", 1)
        actual = normalize_space(row.get(key, ""))
        if actual.lower() != normalize_space(expected).lower():
            return False
    return True


def build_bill_inputs(rows: Iterable[dict[str, str]]) -> list[BillInput]:
    bills: list[BillInput] = []
    for idx, row in enumerate(rows, start=2):
        bill_id = normalize_space(row.get("bill_id", row.get("bill", "")))
        if not bill_id:
            continue

        year = parse_int(row.get("year", ""))
        inline_text = first_nonempty(row, TEXT_COLUMN_CANDIDATES)
        explicit_url = first_nonempty(row, URL_COLUMN_CANDIDATES)
        source_url = explicit_url or derive_source_url(row, bill_id, year)
        bills.append(
            BillInput(
                row_number=idx,
                row=row,
                bill_id=bill_id,
                year=year,
                source_url=source_url,
                bill_text=inline_text,
            )
        )
    return bills


def derive_source_url(row: dict[str, str], bill_id: str, year: int | None) -> str | None:
    state = normalize_space(row.get("state", "")).upper()
    if state != "CA" or year is None:
        return None

    match = re.fullmatch(r"CA\s+([A-Z]+)\s+(\d+)", bill_id.upper())
    if not match:
        return None

    chamber, number = match.groups()
    if year % 2 == 0:
        start_year = year - 1
        end_year = year
    else:
        start_year = year
        end_year = year + 1

    ca_bill_id = f"{start_year}{end_year}0{chamber}{number}"
    return (
        "https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml"
        f"?bill_id={ca_bill_id}"
    )


def fetch_bill_text(bill: BillInput) -> tuple[str, str | None]:
    if bill.bill_text:
        return normalize_bill_text(bill.bill_text), bill.source_url
    if not bill.source_url:
        raise ValueError(f"No bill text or source URL for {bill.bill_id}")

    raw = fetch_url(bill.source_url)
    return html_to_text(raw), bill.source_url


def fetch_url(url: str) -> str:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "bill-operationalization-pipeline/0.1",
            "Accept": "text/html,text/plain,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            return response.read().decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} fetching {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Failed to fetch {url}: {exc.reason}") from exc


def html_to_text(raw: str) -> str:
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        return fallback_html_to_text(raw)

    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    # California LegInfo keeps the bill body in the main document content; when
    # that selector changes, falling back to full-page text is still usable.
    body = soup.select_one("#billTextContainer") or soup.select_one(".bill_text") or soup.body or soup
    return normalize_bill_text(body.get_text("\n"))


def fallback_html_to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?s)</(p|div|h[1-6]|li|tr)>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    return normalize_bill_text(html.unescape(raw))


def analyze_bill_with_metadata(
    client: OpenAI,
    model: str,
    prompt_template: str,
    bill_text: str,
    bill_metadata: dict[str, str | int | None],
) -> str:
    prompt = (
        prompt_template.replace("{{BILL_METADATA}}", json.dumps(bill_metadata, indent=2, ensure_ascii=False))
        .replace("{{BILL_TEXT}}", bill_text)
    )
    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "system",
                "content": (
                    "You extract structured legal-tech coding from statutory text. "
                    "Use only the provided bill text and mark uncertainty explicitly."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    )
    return response.output_text


def normalize_analysis_json(analysis: str) -> str:
    try:
        parsed = json.loads(analysis)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Model did not return valid JSON: {exc}") from exc
    return json.dumps(parsed, indent=2, ensure_ascii=False)


def write_outputs(
    output_dir: Path,
    bill: BillInput,
    analysis: str | None,
    bill_text: str,
    source_url: str | None,
    model: str,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(bill.bill_id)
    analysis_path = output_dir / f"{slug}.analysis.json"
    json_path = output_dir / f"{slug}.metadata.json"
    text_path = output_dir / f"{slug}.bill_text.txt"

    text_path.write_text(bill_text, encoding="utf-8")
    metadata = {
        "bill_id": bill.bill_id,
        "row_number": bill.row_number,
        "year": bill.year,
        "source_url": source_url,
        "model": model,
        "generated_at_unix": int(time.time()),
        "row": bill.row,
    }
    json_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    if analysis is not None:
        analysis_path.write_text(analysis.rstrip() + "\n", encoding="utf-8")
    return analysis_path


def output_exists(output_dir: Path, bill_id: str) -> bool:
    return (output_dir / f"{slugify(bill_id)}.analysis.json").exists()


def prompt_metadata(bill: BillInput, source_url: str | None) -> dict[str, str | int | None]:
    keys = (
        "state",
        "bill_id",
        "bill",
        "year",
        "status_flags",
        "status_passed_1st",
        "status_passed_2nd",
        "status_enacted",
        "version_label",
        "source_tracker",
        "to_review",
        "reason_for_review",
        "post_review_notes",
        "title",
        "status",
        "date_of_last_action",
        "author",
        "topics",
        "summary",
    )
    metadata: dict[str, str | int | None] = {
        "row_number": bill.row_number,
        "resolved_bill_id": bill.bill_id,
        "resolved_source_url": source_url,
    }
    for key in keys:
        value = bill.row.get(key)
        if value not in (None, ""):
            metadata[key] = value
    return metadata


def first_nonempty(row: dict[str, str], keys: tuple[str, ...]) -> str | None:
    for key in keys:
        value = normalize_space(row.get(key, ""))
        if value:
            return value
    return None


def parse_int(value: str) -> int | None:
    try:
        return int(normalize_space(value))
    except ValueError:
        return None


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def normalize_bill_text(value: str) -> str:
    value = html.unescape(value)
    value = value.replace("\xa0", " ")
    value = re.sub(r"[ \t]+\n", "\n", value)
    value = re.sub(r"\n[ \t]+", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    value = value.strip()

    start_patterns = (
        r"(?m)^Date Published:",
        r"(?m)^[A-Z]{1,4}-\d+ .*\(\d{4}-\d{4}\)$",
        r"(?m)^CALIFORNIA LEGISLATURE",
        r"(?m)^The people of the State of California do enact as follows:",
    )
    starts = [match.start() for pattern in start_patterns for match in [re.search(pattern, value)] if match]
    if starts:
        value = value[min(starts) :].strip()

    end_match = re.search(r"(?m)^Back To Top$", value)
    if end_match:
        value = value[: end_match.start()].strip()

    return value


def slugify(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_")


def main() -> int:
    load_dotenv()
    args = parse_args()
    prompt_template = args.prompt_file.read_text(encoding="utf-8")
    rows = [row for row in read_rows(args) if row_matches(row, args)]
    bills = build_bill_inputs(rows)
    if args.limit:
        bills = bills[: args.limit]

    if not bills:
        print("No matching rows.", file=sys.stderr)
        return 1

    client = None if args.dry_run else OpenAI()

    for index, bill in enumerate(bills, start=1):
        if not args.overwrite and not args.dry_run and output_exists(args.output_dir, bill.bill_id):
            print(f"[{index}/{len(bills)}] skipping existing output for {bill.bill_id}")
            continue

        print(f"[{index}/{len(bills)}] fetching {bill.bill_id}", file=sys.stderr)
        bill_text, source_url = fetch_bill_text(bill)
        if len(bill_text) < 500:
            raise RuntimeError(
                f"Fetched suspiciously short text for {bill.bill_id} from {source_url}: "
                f"{len(bill_text)} characters"
            )

        if args.dry_run:
            write_outputs(args.output_dir, bill, None, bill_text, source_url, args.model)
            print(f"dry-run wrote fetched text for {bill.bill_id}", file=sys.stderr)
            continue

        assert client is not None
        print(f"[{index}/{len(bills)}] analyzing {bill.bill_id}", file=sys.stderr)
        analysis = analyze_bill_with_metadata(
            client,
            args.model,
            prompt_template,
            bill_text,
            prompt_metadata(bill, source_url),
        )
        analysis = normalize_analysis_json(analysis)
        analysis_path = write_outputs(args.output_dir, bill, analysis, bill_text, source_url, args.model)
        print(f"wrote {analysis_path}")

        if args.sleep and index < len(bills):
            time.sleep(args.sleep)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
