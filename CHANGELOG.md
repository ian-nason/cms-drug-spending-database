# Changelog

## 1.0.0 (2026-12-23)

- Initial release: the three public CMS drug-spending dashboard files
  (Medicare Part B Spending by Drug, Medicare Part D Spending by Drug,
  Medicaid Spending by Drug), current data.cms.gov catalog editions
  (each carries per-year columns for 2020–2024), exact VARCHAR copies,
  one table per program, `sources` pin table, three `*_annual` unpivot
  views (names mapped, values untouched).
- The three programs have different universes and denominators (Part B FFS
  claims per HCPCS; Part D gross covered costs NOT net of rebates/DIR;
  Medicaid amounts reimbursed NOT net of rebates, no beneficiary counts) —
  documented everywhere; never sum across programs.
