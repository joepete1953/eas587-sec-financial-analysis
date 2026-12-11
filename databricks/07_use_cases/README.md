# Use cases – from research questions to evidence

## What was done and why it is necessary

Turn the modeling and descriptive results into useful analyst-facing screening and anomaly-investigation datasets.

## Inputs required

Gold descriptive facts, text and `model_table_v4`; original metrics and predictions from 05A; FRED and peer context from 04; event results from 06B. The final selected screen is created later by 05B.

## How we did it, what we tried and what the stage produces

## Use Case 1 — Early warning
Question: can filing-time financial and note features help rank a detected future going-concern warning? Regulators, auditors and analysts can allocate limited review capacity. Data: SEC numerical and note features, FRED and prior-quarter peer context. Final selected asset-normalized LR captures 109/445 positive historical filings in the highest-ranked 5% (24.49% recall, 8.64% precision). Latest eligible company snapshot has 5,362 companies and 269 priorities, all future outcomes unevaluated. Historical positive examples: Rivulet Entertainment (2024-09-11 → 2025-07-24, 316 days), Spectral Capital (2025-06-24 → 2025-07-07, 13 days), Defense Technologies International (2025-09-25 → 2025-12-08, 74 days). These are retrospective lead times relative to detected labels, not real-time issued alerts. Show failures as well: Envirotech Vehicles missed, Cannaisseur flagged without a detected warning.

## Use Case 2 — What is unusual by industry?
Question: which financial changes are unusually large, and how do company disclosures, sector and FX context help explain them? Beneficiaries: analysts and compliance researchers. Use descriptive 3-IQR concept flags, peer ratios, industry loss rates, FRED grouping and note/event extraction. 83,815 observations, 36,569 flagged filings, 7,645 companies, 36,427 filings with notes (99.61%). Loss heatmap selects a latest annual-duration net income observation per company-year; 2026 incomplete. Revenue anomaly rates differ across FX trends and policy detection groups; the comparison is descriptive. Local Bounti's older comparative values and QXO financing/acquisition demonstrate genuine changes with possible legitimate explanations. Open original filing URLs supplied in queue. A flag is neither a fraud allegation nor a calibrated distress probability.

## Running the use-case notebook
Run `07A_Use_Case_Datasets.ipynb` (extended Steps 8 and 10) after Stage 04, 05A and 06B. It generates `uc1_company_screening_v1`, `uc1_company_cases_v1`, `uc2_industry_summary_v1`, `uc2_industry_anomalies_v1`, `uc2_currency_anomalies_v1`, `uc2_loss_heatmap_v1`, `uc2_ai_event_summary_v1`, `investigation_anomalies_v1`, `investigation_queue_v1`. Next, run 05B for the size-aware model, which writes revised UC1 screening and cases. Run 06C after the investigation queue is available to generate initial AI investigation reports. Use the isolated workspace and build guard, not the existing project tables. Verify the output counts. The actual case studies are preserved in the final notebook. Final notebook Section 5 and application present current results. Model scores reflect imperfect disclosure labels, not independent adjudication.

[Return to run order](../../RUN_ORDER.md)

## What worked and what did not

Historical review captures 109/445 detected future warnings in the selected top 5%, but missed cases and false positives remain. The anomaly queue gives context rather than a fraud verdict. Latest screening outcomes are unknown.

## Executable artifact and reproduction

[07A_Use_Case_Datasets.ipynb](07A_Use_Case_Datasets.ipynb). Follow the stage-specific run instructions above and the [complete run order](../../RUN_ORDER.md). The original executed notebooks are in [notebooks/](../../notebooks/).

**Where to review the original execution:** [Project_Phase3_Extended.ipynb](../../notebooks/Project_Phase3_Extended.ipynb) — Steps 8 and 10, plus Step 24E-FIX for revised screening. The original files contain their saved outputs; the extracted build notebooks are not a second executed run.
