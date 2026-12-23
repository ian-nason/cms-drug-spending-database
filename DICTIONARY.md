# cms-drug-spending data dictionary

Source: [CMS Medicare & Medicaid Spending by Drug dashboards](https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug)
All source columns are exact VARCHAR copies. Brand/generic/manufacturer names are the official published values ('*' = multiple names for the code, '**' = name unavailable; 'Overall' manufacturer rows are per-drug roll-ups - never sum them with per-manufacturer rows). part_b (Part B FFS claims, per HCPCS), part_d (Part D gross covered drug costs, NOT net of rebates/DIR) and medicaid (Medicaid amounts reimbursed, NOT net of rebates; no beneficiary counts) have DIFFERENT universes and denominators - never sum or compare across the three. The *_annual views unpivot year columns (names mapped, values untouched); the dashboards' own change/CAGR/ASP metrics stay in the wide base tables.

## medicaid

Medicaid Spending by Drug dashboard file, exact VARCHAR copy. One row per brand x generic x manufacturer ('Overall' rows are per-drug roll-ups): per-year total (amounts reimbursed, NOT rebate-net) spending, dosage units, claims, weighted average spending per dosage unit and per claim, outlier flag, plus the dashboard's own change/CAGR metrics. No beneficiary counts are published. A different universe from part_b and part_d; never sum across programs.

Rows: 18,511

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Brnd_Name | VARCHAR | 0.0% | 12 Hour Nasal Decongestant | brand name as published by CMS ('*' multiple, '**' unavailable); part_d and medicaid tables share this spelling universe only loosely - match with care, never across programs for dollar comparisons |
| Gnrc_Name | VARCHAR | 0.0% | 0.9 % Sodium Chloride | generic name as published by CMS ('*' multiple, '**' unavailable) |
| Tot_Mftr | VARCHAR | 0.0% | 1 |  |
| Mftr_Name | VARCHAR | 0.0% | Aadi Bioscience | manufacturer name; 'Overall' rows are per-drug roll-ups - never sum 'Overall' with per-manufacturer rows |
| Tot_Spndng_2020 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2020 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2020 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2020 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Clm_2020 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2020 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2021 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2021 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2021 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2021 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Clm_2021 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2021 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2022 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2022 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2022 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2022 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Clm_2022 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2022 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2023 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2023 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2023 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2023 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Clm_2023 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2023 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2024 | VARCHAR | 0.0% | 0 |  |
| Tot_Dsg_Unts_2024 | VARCHAR | 0.0% | 1.25 |  |
| Tot_Clms_2024 | VARCHAR | 0.0% | 100 |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2024 | VARCHAR | 0.0% | 0 |  |
| Avg_Spnd_Per_Clm_2024 | VARCHAR | 0.0% | 0 |  |
| Outlier_Flag_2024 | VARCHAR | 0.0% | 0 |  |
| Chg_Avg_Spnd_Per_Dsg_Unt_23_24 | VARCHAR | 0.0% |  |  |
| CAGR_Avg_Spnd_Per_Dsg_Unt_20_24 | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2024-01-01 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | be64fce3-e835-4589-b46b-024198e524a6 | data.cms.gov dataset UUID; joins sources.dataset_uuid |

## part_b

Medicare Part B Spending by Drug dashboard file, exact VARCHAR copy. One row per HCPCS code: per-year total spending, dosage units, claims, beneficiaries, average spending per dosage unit/claim/beneficiary, outlier flag, plus ASP price and the dashboard's own change/CAGR metrics. Part B fee-for-service drug claims only - a different universe from part_d and medicaid; never sum across programs.

Rows: 799

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| HCPCS_Cd | VARCHAR | 0.0% | 90371 | HCPCS billing code (Part B only); joins other CMS files keyed on HCPCS |
| HCPCS_Desc | VARCHAR | 0.0% | 5% dextrose/normal saline (500 ml = 1 unit) |  |
| Brnd_Name | VARCHAR | 0.0% | Abecma | brand name as published by CMS ('*' multiple, '**' unavailable); part_d and medicaid tables share this spelling universe only loosely - match with care, never across programs for dollar comparisons |
| Gnrc_Name | VARCHAR | 0.0% |  | generic name as published by CMS ('*' multiple, '**' unavailable) |
| Tot_Spndng_2020 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2020 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2020 | VARCHAR | 0.0% |  |  |
| Tot_Benes_2020 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Dsg_Unt_2020 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Clm_2020 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Bene_2020 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2020 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2021 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2021 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2021 | VARCHAR | 0.0% |  |  |
| Tot_Benes_2021 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Dsg_Unt_2021 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Clm_2021 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Bene_2021 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2021 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2022 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2022 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2022 | VARCHAR | 0.0% |  |  |
| Tot_Benes_2022 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Dsg_Unt_2022 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Clm_2022 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Bene_2022 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2022 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2023 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2023 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2023 | VARCHAR | 0.0% |  |  |
| Tot_Benes_2023 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Dsg_Unt_2023 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Clm_2023 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Bene_2023 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2023 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2024 | VARCHAR | 0.0% | 10.74 |  |
| Tot_Dsg_Unts_2024 | VARCHAR | 0.0% | 10021005 |  |
| Tot_Clms_2024 | VARCHAR | 0.0% | 100 |  |
| Tot_Benes_2024 | VARCHAR | 0.0% |  |  |
| Avg_Spndng_Per_Dsg_Unt_2024 | VARCHAR | 0.0% | 0.00374501 |  |
| Avg_Spndng_Per_Clm_2024 | VARCHAR | 0.0% | 0.100178571 |  |
| Avg_Spndng_Per_Bene_2024 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2024 | VARCHAR | 0.0% | 0 |  |
| Avg_DY24_ASP_Price | VARCHAR | 0.0% | 0.003 |  |
| Chg_Avg_Spndng_Per_Dsg_Unt_23_24 | VARCHAR | 0.0% |  |  |
| CAGR_Avg_Spnd_Per_Dsg_Unt_20_24 | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2024-01-01 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 76a714ad-3a2c-43ac-b76d-9dadf8f7d890 | data.cms.gov dataset UUID; joins sources.dataset_uuid |

## part_d

Medicare Part D Spending by Drug dashboard file, exact VARCHAR copy. One row per brand x generic x manufacturer ('Overall' rows are per-drug roll-ups): per-year total (gross, NOT rebate-net) spending, dosage units, claims, beneficiaries, weighted average spending per dosage unit, per claim, per beneficiary, outlier flag, plus the dashboard's own change/CAGR metrics. A different universe from part_b and medicaid; never sum across programs.

Rows: 14,536

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Brnd_Name | VARCHAR | 0.0% | 1st Tier Unifine Pentips | brand name as published by CMS ('*' multiple, '**' unavailable); part_d and medicaid tables share this spelling universe only loosely - match with care, never across programs for dollar comparisons |
| Gnrc_Name | VARCHAR | 0.0% | 0.9 % Sodium Chloride | generic name as published by CMS ('*' multiple, '**' unavailable) |
| Tot_Mftr | VARCHAR | 0.0% | 1 |  |
| Mftr_Name | VARCHAR | 0.0% | 3M Espe Dental | manufacturer name; 'Overall' rows are per-drug roll-ups - never sum 'Overall' with per-manufacturer rows |
| Tot_Spndng_2020 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2020 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2020 | VARCHAR | 0.0% |  |  |
| Tot_Benes_2020 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2020 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Clm_2020 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Bene_2020 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2020 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2021 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2021 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2021 | VARCHAR | 0.0% |  |  |
| Tot_Benes_2021 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2021 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Clm_2021 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Bene_2021 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2021 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2022 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2022 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2022 | VARCHAR | 0.0% |  |  |
| Tot_Benes_2022 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2022 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Clm_2022 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Bene_2022 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2022 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2023 | VARCHAR | 0.0% |  |  |
| Tot_Dsg_Unts_2023 | VARCHAR | 0.0% |  |  |
| Tot_Clms_2023 | VARCHAR | 0.0% |  |  |
| Tot_Benes_2023 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2023 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Clm_2023 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Bene_2023 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2023 | VARCHAR | 0.0% |  |  |
| Tot_Spndng_2024 | VARCHAR | 0.0% | 10000186.57 |  |
| Tot_Dsg_Unts_2024 | VARCHAR | 0.0% | 1.8 |  |
| Tot_Clms_2024 | VARCHAR | 0.0% | 100 |  |
| Tot_Benes_2024 | VARCHAR | 0.0% |  |  |
| Avg_Spnd_Per_Dsg_Unt_Wghtd_2024 | VARCHAR | 0.0% | 0.0037973407 |  |
| Avg_Spnd_Per_Clm_2024 | VARCHAR | 0.0% | 0.2792857143 |  |
| Avg_Spnd_Per_Bene_2024 | VARCHAR | 0.0% |  |  |
| Outlier_Flag_2024 | VARCHAR | 0.0% |  |  |
| Chg_Avg_Spnd_Per_Dsg_Unt_23_24 | VARCHAR | 0.0% |  |  |
| CAGR_Avg_Spnd_Per_Dsg_Unt_20_24 | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2024-01-01 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 7e0b4365-fd63-4a29-8f5e-e0ac9f66a81b | data.cms.gov dataset UUID; joins sources.dataset_uuid |

## sources

One row per pinned official CMS source file: catalog identity, download URL, SHA-256, bytes, HTTP Last-Modified, retrieval instant, catalog modified date, temporal coverage, row/column counts, data-dictionary links and universe note.

Rows: 3

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| table_name | VARCHAR | 0.0% | medicaid |  |
| role | VARCHAR | 0.0% | dsd_mcd |  |
| family_title | VARCHAR | 0.0% | Medicaid Spending by Drug |  |
| title | VARCHAR | 0.0% | Medicaid Spending by Drug : 2024-01-01 |  |
| edition | VARCHAR | 0.0% | 2024-01-01 |  |
| dataset_uuid | VARCHAR | 0.0% | 76a714ad-3a2c-43ac-b76d-9dadf8f7d890 |  |
| url | VARCHAR | 0.0% | https://data.cms.gov/sites/default/files/2026-06/6616fc91-eb70-404c-9f27-1448... |  |
| source_file | VARCHAR | 0.0% | DSD_MCD_RY26_P06_V20_D24_BGM.csv |  |
| bytes | BIGINT | 0.0% | 319191 |  |
| sha256 | VARCHAR | 0.0% | 29294c174ee7ad6cbe97008b85af3f2887ff2600e6bb95503064fd5f27ae6624 |  |
| last_modified | VARCHAR | 0.0% | Tue, 09 Jun 2026 11:36:23 GMT |  |
| retrieved_utc | VARCHAR | 0.0% | 2026-12-23T03:01:36Z |  |
| catalog_modified | VARCHAR | 0.0% | 2026-06-25 |  |
| catalog_temporal_start | VARCHAR | 0.0% | 2024-01-01 |  |
| catalog_temporal_end | VARCHAR | 0.0% | 2024-12-31 |  |
| encoding | VARCHAR | 0.0% | utf-8 |  |
| rows | BIGINT | 0.0% | 14536 |  |
| cols | INTEGER | 0.0% | 36 |  |
| dictionary_page | VARCHAR | 0.0% | https://data.cms.gov/resources/medicaid-spending-by-drug-data-dictionary |  |
| dictionary_file_url | VARCHAR | 0.0% | https://data.cms.gov/sites/default/files/2026-06/Medicaid%20Spending%20by%20D... |  |
| landing_page | VARCHAR | 0.0% | https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid... |  |
| universe_note | VARCHAR | 0.0% | Medicaid state drug utilization; amounts reimbursed NOT net of rebates; no be... |  |
