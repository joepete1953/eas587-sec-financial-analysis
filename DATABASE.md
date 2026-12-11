# Database and data access

The submitted database is the team's existing Unity Catalog Delta tables, not an SQLite file or a copy of the SEC dataset in GitHub. The saved notebooks refer to fully qualified `workspace.sec_bronze`, `workspace.sec_silver` and `workspace.sec_gold` names. Use the same workspace for review; a reviewer must have catalog/schema usage and table read permissions, as well as authorized compute. Notebook access alone is not enough to run a query.

## Shared workspace location

[Open the Phase 3 submission folder](https://dbc-b49c5dc7-c5a7.cloud.databricks.com/browse/folders/2153050414988727?o=7474657124361480), or navigate to `Workspace` → `Users` → `shreyasaravind56@gmail.com` → `Phase_3_submission`.

The workspace path is `/Workspace/Users/shreyasaravind56@gmail.com/Phase_3_submission`. It contains the three project notebooks (`Project_Phase3`, `Project_Phase3_Extended`, `Project_Phase3_Final`) and the shared `sec-financial-intelligence-v3-1` application source folder. The data is accessed separately through **Catalog** → **workspace** → **sec_bronze**, **sec_silver** or **sec_gold**. Authorized notebook and Unity Catalog permissions are required independently.

## Original data and raw staging

We download [SEC Financial Statement and Notes Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-notes-data-sets) from `https://www.sec.gov/files/dera/data/financial-statement-notes-data-sets/<package>_notes.zip`. The date range is October 2021 through September 2026. There are 16 quarterly packages (`2021q4`–`2025q3`) and 12 monthly packages (`2025_10`–`2026_09`). The raw Volume `/Volumes/workspace/sec_bronze/raw` is a working download area, not a permanent archive of the ZIP files. The original loader removes the extracted package directory after successful loading. `01_Bronze_Ingest.ipynb` performs the downloads and table creation from scratch.

The external secondary source is [FRED DTWEXBGS](https://fred.stlouisfed.org/series/DTWEXBGS). The secondary-data notebook downloads the CSV and builds the monthly series. Industry peer benchmarks come from the SEC data itself.

## Table map

| Layer | Table(s) | Purpose / saved count |
|---|---|---|
| Bronze | `sub`, `num`, `txt` | Raw filings (500,931), numeric facts (160,237,275), text blocks (26,619,456). |
| Bronze | `tag`, `dim`, `ren`, `cal`, `pre` | Tag definitions, dimensions, rendering, calculations and presentation structure. |
| Silver | `sub`, `num`, `txt` | 125,887 filings, 46,383,488 facts, 492,859 selected notes. |
| Gold | `numeric_facts`, `text_features` | Comparable financial observations (1,163,994) and filing text features. |
| Gold | `model_table` | Legacy model input, present in the saved workspace; original creation cell absent from exports; Extended Steps 27A–27B confirmed table history but query history was inaccessible. |
| Gold | `gc_filing_candidates_v2`, `model_table_v2` | Refined labels and point-in-time model features (121,885 rows in v2). |
| Gold | `fred_usd_daily`, `fred_usd_monthly`, `model_table_v3` | FRED observations (1,935), monthly aggregates (81) and joined data. |
| Gold | `industry_peer_benchmarks`, `model_table_v4` | 1,387 industry-quarter benchmarks and final 121,885-row feature table. |
| Gold | `ai_gc_check`, `ai_event_sample`, `ai_event_raw`, `ai_event_results` | Label audit (45 notes) and event extraction (48 notes). |
| Gold | `ml_metrics_v1`, `ml_predictions_v1`, `ml_feature_effects_v1` | Original model metrics, stored rankings and reconstructable LR coefficients. |
| Gold | `ml_size_aware_metrics_v2`, `ml_size_aware_size_audit_v2`, `ml_size_aware_predictions_v2`, `ml_size_aware_effects_v2` | Revised metrics, size analysis, 61,168 scores and model parameters. |
| Gold | `uc1_company_screening_v1`, `uc1_company_cases_v1`, `uc1_company_screening_v2`, `uc1_company_cases_v2` | Original and selected revised early-warning results, including retrospective cases. |
| Gold | `uc2_industry_summary_v1`, `uc2_industry_anomalies_v1`, `uc2_currency_anomalies_v1`, `uc2_loss_heatmap_v1`, `uc2_ai_event_summary_v1` | Sector, currency, loss and event comparisons. |
| Gold | `investigation_anomalies_v1`, `investigation_queue_v1`, `investigation_ai_reports_v1` | 83,815 anomaly rows, 36,569 review filings and six saved AI reports. |

`adsh` is the SEC filing accession identifier and links facts and notes to filings. `cik` identifies the reporting company. Filing date (`filed`) and financial reporting period (`period`/`ddate`) serve different purposes. Descriptive facts use the latest filed comparative values; point-in-time ML features only use information available at the relevant filing date. They should not be substituted for one another.

## Quick read-only checks in Databricks

Use a SQL notebook cell or the SQL editor with the appropriate permissions:

```sql
SHOW TABLES IN workspace.sec_bronze;
SHOW TABLES IN workspace.sec_silver;
SHOW TABLES IN workspace.sec_gold;
SELECT COUNT(DISTINCT _source_package) AS packages FROM workspace.sec_bronze.sub;
SELECT COUNT(*) AS filings FROM workspace.sec_gold.model_table_v4;
SELECT * FROM workspace.sec_gold.ml_metrics_v1 LIMIT 12;
SELECT * FROM workspace.sec_gold.ml_size_aware_metrics_v2;
SELECT * FROM workspace.sec_gold.uc1_company_cases_v2 LIMIT 9;
SELECT COUNT(*) AS flagged_filings FROM workspace.sec_gold.investigation_queue_v1;
```

Expected inventory: 8 Bronze, 3 Silver and 33 Gold tables (44 total). Expected package count: 28. The final notebook contains the more detailed 62-check audit. These queries do not modify any table.

A full new build requires internet access to SEC and FRED, volume creation and table write permissions, Databricks-managed Spark and a permitted AI endpoint. Use a separate authorized workspace for this path, not the existing project database.
