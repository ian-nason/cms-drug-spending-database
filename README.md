# cms-drug-spending-database

Reproducible builder for the **cms-drug-spending** DuckDB database: the
three public CMS drug-spending dashboard files, current official editions
(each carries per-year columns for 2020-2024), each an exact VARCHAR copy
in its own table.

| Dashboard (data.cms.gov) | Table | Grain |
|---|---|---|
| Medicare Part B Spending by Drug | `part_b` | HCPCS code |
| Medicare Part D Spending by Drug | `part_d` | brand x generic x manufacturer (incl. 'Overall' roll-ups) |
| Medicaid Spending by Drug | `medicaid` | brand x generic x manufacturer (incl. 'Overall' roll-ups) |

Plus the `sources` pin table and three `*_annual` unpivot views (one row
per drug per year; column names mapped, values untouched).

Published release: https://huggingface.co/datasets/Nason/cms-drug-spending-database

## Build

```bash
uv run python build_database.py --workdir /path/to/work
uv run pytest tests/
```

`tools/freeze_plan.py` regenerates `plan.json` from a fresh verified
download sweep; `tools/check_source.py` is the (manual, annual) drift check.

## Faithful-copy contract and rights

- CMS-published aggregate dashboard files; brand/generic/manufacturer names
  are part of the official public files and are retained exactly as
  published ('*' = multiple names for the code, '**' = unavailable).
  **Nothing external is mapped in** (no NDC crosswalks, no added name
  normalization).
- Every source column stays VARCHAR under its exact source name; blanks
  load as `''` (never NULL); row provenance `source_edition`,
  `source_dataset_id`.
- Gates per file: pinned SHA-256/bytes; frozen row count in BOTH readers;
  independent python-csv scan equals the loaded table cell-for-cell;
  grain uniqueness; zero NULLs.

## The one rule that matters

**The three programs have different universes and denominators — never sum
or compare dollar totals across the three tables.**

- `part_b`: Medicare Part B fee-for-service drug claims, per HCPCS code.
- `part_d`: Part D prescription drug events, gross covered drug costs —
  NOT net of rebates or DIR (which are confidential).
- `medicaid`: Medicaid state drug utilization amounts reimbursed — NOT net
  of Medicaid Drug Rebate Program rebates; no beneficiary counts published.
- 'Overall' manufacturer rows are per-drug roll-ups: never sum them
  together with per-manufacturer rows of the same drug.
