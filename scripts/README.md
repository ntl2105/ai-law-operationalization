# Bill operationalization pipeline

This folder contains a first-pass pipeline for turning bill rows into structured
OpenAI analyses.

## Current data-source behavior

- The connected Google Sheet tab is `CA_bills`.
- The sheet has bill metadata, summaries, review flags, and review notes.
- It does not currently expose full statutory text in the visible columns.
- The sheet's unauthenticated CSV export returns `401 Unauthorized`, so the
  script should use the local CSV mirror unless the sheet is made public or
  Google API auth is added.

## Run a dry-run fetch

```bash
python3 scripts/analyze_bills.py \
  --input multistate_ca_2026_ai_legislation_raw.csv \
  --bill-id "CA AB 1064" \
  --dry-run \
  --overwrite
```

This writes fetched bill text and metadata under `outputs/bill_analyses/` but
does not call the OpenAI API.

## Run an OpenAI analysis

Set `OPENAI_API_KEY`, then run:

```bash
python3 scripts/analyze_bills.py \
  --input multistate_ca_2026_ai_legislation_raw.csv \
  --bill-id "CA AB 1064"
```

Outputs:

- `outputs/bill_analyses/<BILL_ID>.bill_text.txt`
- `outputs/bill_analyses/<BILL_ID>.metadata.json`
- `outputs/bill_analyses/<BILL_ID>.analysis.json`

## Bill text resolution

The script uses this priority order:

1. Inline bill text column, if present: `bill_text`, `full_text`,
   `statutory_text`, or `text`.
2. Explicit URL column, if present: `bill_text_url`, `text_url`, `source_url`,
   `leginfo_url`, or `url`.
3. California LegInfo URL derived from `state`, `bill_id`, and `year`.

For example, `CA AB 1064` in the 2025-2026 session maps to:

```text
https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml?bill_id=202520260AB1064
```
