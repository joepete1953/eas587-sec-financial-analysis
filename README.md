# SEC Financial Intelligence

EAS 587 – Data Intensive Computing | University at Buffalo | Fall 2026  
Team KA 05: Joebin Peter Soosairaj and Shreyas Aravind

We used five years of SEC financial statements and notes to build a financial intelligence workflow in Databricks. The idea was to help an analyst decide which filings deserve a closer look, rather than treat unusual numbers as evidence of fraud.

## Research questions and project objectives

**Early warning:** Can we use the information available on a filing date to rank companies that later disclose going-concern doubt within 365 days? Our selected asset-normalized logistic regression captured 109 of 445 detected future warnings in the highest-ranked 5% of the historical test filings. The latest screening contains 5,362 eligible companies, of which 269 are prioritized; their future outcomes are not yet known.

**Financial anomaly investigation:** Which financial changes are unusually large, and how can the disclosures, industry peers and currency movements help explain them? We found 83,815 outlying observations across 36,569 filings and 7,645 companies. Selected notes are available for 99.61% of flagged filings.

## Architecture and data engineering

We implemented the workflow with Databricks-managed Apache Spark, Delta tables and Unity Catalog. The raw and cleaned data remain separate from the analytical products. This matters because the two research questions use different time perspectives: historical financial comparisons can use the latest filed comparative values, while predictive features must reflect information available on the filing date.

```text
SEC financial statements and notes (28 ZIP packages)
    | download, extract, retain package lineage
    v
Bronze: 8 raw Delta tables
    | filter forms, type fields, standardize consolidated USD facts and notes
    v
Silver: 3 cleaned Delta tables
    |-- descriptive Gold: comparable facts, YoY outliers, text features
    |-- going-concern audit and point-in-time Gold: forward-looking labels
    v
FRED dollar index + prior-quarter industry peer benchmarks
    |
    v
Gold: 33 analytical Delta tables (including model_table_v4)
    |-- ML: original experiments, size-aware refinement, screening
    |-- ai_query(): label audit, event extraction, investigation reports
    v
Early-warning screening + anomaly investigation
    |
    v
Final notebook, embedded analytical dashboard and Streamlit application
```

### Data acquisition and transformation

The ingestion starts with public [SEC Financial Statement and Notes Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-notes-data-sets), not preloaded tables. We download 16 quarterly packages from 2021 Q4 through 2025 Q3 and 12 monthly packages from October 2025 through September 2026. Each ZIP is extracted in a Databricks Volume; Spark reads the tab-separated files and adds package and ingestion timestamps. Package-level delete/append avoids accumulating duplicate reloads. The switch from quarterly to monthly filenames was an important practical correction to the loader.

| Data product | Saved size | Transformation |
|---|---:|---|
| Bronze submissions | 500,931 | Preserve original raw submission rows |
| Bronze numeric facts | 160,237,275 | Preserve original values and lineage |
| Bronze text blocks | 26,619,456 | Preserve original disclosures |
| Silver filings | 125,887 | 10-K, 10-Q and amendments; typed identifiers and dates |
| Silver numerical facts | 46,383,488 | Consolidated USD, no dimensions or co-registrants, durations 0–4 quarters |
| Silver notes | 492,859 | 13 selected disclosure types, cleaned text up to 6,000 characters |
| Gold descriptive facts | 1,163,994 | 19 concepts, comparable periods, latest filed observations |
| Gold model-ready filings | 121,885 | Filing-time features, refined labels, economic and industry context; 106 columns |

The descriptive pipeline matches observations one year apart and calculates `(current - prior) / abs(prior)` where the prior value is nonzero. A concept-specific outlier lies outside the quartile bounds by more than three IQRs. The prediction pipeline instead builds separate point-in-time features, so later comparative figures do not enter an earlier filing's predictors. The forward-looking target is a detected positive going-concern disclosure during days 1–365 after the anchor filing; current positives, uncertain labels and unobservable outcomes are excluded from the evaluation cohort.

### Secondary data integration

We selected the FRED nominal broad U.S. dollar index (`DTWEXBGS`) because exchange-rate context may help interpret unusual reported financial changes. The notebook downloads daily data from FRED, aggregates it by month, calculates monthly, three-month and annual changes and joins the month **two months before** each filing month. The saved dataset contains 1,935 daily observations and 81 usable monthly observations; all 121,885 modeling filings matched. Dollar strengthening means a three-month change above +2%, weakening below −2%, and stable otherwise.

We also built industry peer benchmarks from SEC records (not an additional external source). Six financial ratios are compared with prior-quarter industry medians and IQRs, requiring at least 20 valid peers per ratio and at least two available ratios. There are 1,387 industry-quarter groups and 101,306 scored filings (83.12% coverage). FRED and peer context are integrated in `model_table_v3` and `model_table_v4` and are used in both the ML experiments and the anomaly analysis.

## Accessing the Databricks workspace

The implemented Phase 3 project is available in the shared Databricks folder **`Phase_3_submission`** under Shreyas Aravind's workspace account (`shreyasaravind56@gmail.com`).

[Open the Phase 3 submission folder in Databricks](https://dbc-b49c5dc7-c5a7.cloud.databricks.com/browse/folders/2153050414988727?o=7474657124361480). Sign in using an account that has been granted access to the project workspace.

To navigate there manually, open **Workspace** in the left sidebar, expand **Users**, select **`shreyasaravind56@gmail.com`**, and open **`Phase_3_submission`**.

```text
Workspace/
└── Users/
    └── shreyasaravind56@gmail.com/
        └── Phase_3_submission/
            ├── Project_Phase3
            ├── Project_Phase3_Extended
            ├── Project_Phase3_Final
            └── sec-financial-intelligence-v3-1/
```

| Workspace item | Contents |
|---|---|
| `Project_Phase3` | SEC acquisition, ingestion, cleaning, Gold preparation and initial experiments. |
| `Project_Phase3_Extended` | Extended feature engineering, secondary data, ML and AI experiments, use-case datasets and model refinement. |
| `Project_Phase3_Final` | Completed results, saved verification checks and embedded analytical dashboard. |
| `sec-financial-intelligence-v3-1/` | Shared Streamlit application source folder. |

The notebooks are also included in this repository with their saved outputs. The [live Streamlit application](https://sec-financial-intelligence-7474657124361480.aws.databricksapps.com) is available when its Databricks compute and permissions allow; the embedded dashboard in `Project_Phase3_Final` retains the analytical results without relying on the live app. The workspace folder contains the notebooks and application files; the data tables themselves are in Unity Catalog, as described below. Folder access, data permissions and app availability are separate.

## Where the database is

The project database lives in the team's Databricks Unity Catalog, in catalog `workspace`. It is not a local database file in this repository. The raw SEC ZIP files and Delta table contents are not bundled here. The instructor and TA need access to the existing workspace, the notebooks, and the underlying tables to run the analytical queries. For a separate rebuild, the ingestion notebooks download the public source data themselves.

| Schema / volume | Contents | Saved results |
|---|---|---:|
| `workspace.sec_bronze` | Raw SEC tables, kept as strings with package lineage | 8 tables |
| `/Volumes/workspace/sec_bronze/raw` | Temporary ZIP download and extraction area | 28 packages processed; extracted package folders cleaned up |
| `workspace.sec_silver` | Cleaned `sub`, `num`, `txt` tables | 3 tables |
| `workspace.sec_gold` | Financial facts, features, models, AI results and use-case datasets | 33 tables |

The main analytical input is `workspace.sec_gold.model_table_v4` (121,885 filings, 106 columns). The descriptive anomaly analysis uses `workspace.sec_gold.numeric_facts` (1,163,994 rows). The final selected screen is `workspace.sec_gold.uc1_company_screening_v2`. See [data and table guide](DATABASE.md) for the important tables, their purposes and read-only SQL checks.

## The three notebooks

All three project notebooks are together under [`notebooks/`](notebooks/). The three exports retain the actual development sequence and saved results.

| Notebook | What it contains | How to use it |
|---|---|---|
| [Project_Phase3.ipynb](notebooks/Project_Phase3.ipynb) | SEC download, Bronze, Silver, descriptive Gold, early experiments and first AI label audit | Creates the initial data layers and records the first experiments. Includes table-writing cells. |
| [Project_Phase3_Extended.ipynb](notebooks/Project_Phase3_Extended.ipynb) | Revised labels, point-in-time features, FRED, peers, 12 original ML experiments, use-case tables, AI investigations and size-aware refinement | Consumes the initial tables and builds the current analytical datasets. Includes table-writing cells and earlier iterations. |
| [Project_Phase3_Final.ipynb](notebooks/Project_Phase3_Final.ipynb) | Independent read-only walkthrough, both research outcomes, AI quality, model comparison, 62 verification checks and embedded dashboard | Reads the completed analytical tables, verifies saved results and displays the project dashboard. |

These are the three final Databricks exports supplied on December 11. The files are unchanged, including their code, cell order, outputs and notebook metadata. The final notebook already includes the executed HTML dashboard; nothing has been appended or regenerated in the export. GitHub may not render Databricks-specific HTML or widgets exactly as the workspace does. Open the shared notebooks in Databricks for the intended view.

## How the three notebooks work together

The notebooks are successive parts of the same project, not three separate databases. Each reads or writes the same named Unity Catalog tables. We retained the original executed notebooks so the development decisions and intermediate results are visible. The smaller stage artifacts below are provided for a controlled rebuild, not as replacements for the executed notebooks.

### 1. Project_Phase3 — data foundation and first experiments

- **Bronze (export cells 2–13):** test SEC connectivity, create the catalog schema and raw Volume, download the 2022 Q3 sample, then download and load the rest of the 28 packages. Inspect the raw filings, values, dimensions and disclosures. The switch to monthly packages after 2025 Q3 is handled in the loader.
- **Silver (cells 15–18 and 20–22):** clean and type filings and financial facts, include amendments, select and clean disclosure text. Save three Silver tables.
- **Gold (cells 19 and 23):** map financial tags, create comparable facts, calculate annual changes and text features. Save `numeric_facts` and `text_features`.
- **Initial experiments (cells 24–31):** inspect the legacy model input, compare the first numerical/text models, run a company-disjoint test and use SQL `ai_query()` for the first going-concern audit. The audit is an input to the Extended notebook.

### 2. Project_Phase3_Extended — integration, models and research datasets

- **Steps 2A–3 (cells 0–5):** audit the existing database, examine disagreements, refine going-concern labels and reconstruct the point-in-time `model_table_v2`.
- **Steps 4–6 (cells 6–8):** download FRED data, create monthly currency features, join the lagged index, build prior-quarter peer benchmarks (`model_table_v3` and `model_table_v4`), and extract acquisition/borrowing events with `ai_query()`.
- **Steps 7–10 (cells 9–15):** train the 12 original final-suite experiments, persist metrics and predictions, generate early-warning and anomaly datasets, display the exploratory dashboard and prepare the investigation queue.
- **Steps 11–15 (cells 16–24):** retrieve financial evidence, generate initial AI reports, support analyst questions, refine the prompt for period alignment and build the investigation studio. Interactive questions require model-serving access and are optional during reproduction.
- **Steps 24A–24E-FIX (cells 27–32):** audit existing outputs, reconstruct the enriched LR scores, compare relative and asset-normalized features and save six new result tables. The original save attempt failed; the subsequent correction saved all six successfully.
- **Steps 27A–27B (cells 33–34):** inspect the legacy `model_table` history. The table exists, but the original creation statement could not be recovered because the account lacked `USE SCHEMA` on `system.query`. The current v2–v4 path does not require that missing creation statement.

### 3. Project_Phase3_Final — review and verification

- **Sections 0–2:** environment setup, research questions, read-only database inventory, Bronze/Silver/Gold examples, FRED and peer coverage.
- **Sections 3–4:** final modeling cohorts, comparative metrics, size-aware refinement, saved `ai_query()` results, and the optional live example (disabled by default).
- **Sections 5–6:** historical early-warning cases, latest screening, anomalies, QXO and Local Bounti, sector/currency charts, application link and conclusions.
- **Appendix and last dashboard cell:** 62 saved-result checks, 12 recalculated temporal metric sets, 91,752 reconstructed LR predictions, then the complete self-contained analytical dashboard. The final dashboard output is already saved in the export; run only its cell if a fresh rendering is needed.

Cell indices above are zero-based export positions. They identify where the implementation lives, not a suggestion to run arbitrary cells without their prerequisites.

## Notebook execution and dependencies

The original three notebooks share the same Unity Catalog database. Their execution dependencies are `Project_Phase3` → `Project_Phase3_Extended` → `Project_Phase3_Final`. All three exports contain the saved outputs from their execution in Databricks.

- **Project_Phase3:** requires authorized Spark compute, network access to SEC, and permission to create the raw Volume and Delta tables. It downloads the data and builds the initial layers. Its historical experiments also refer to the legacy `model_table` described below.
- **Project_Phase3_Extended:** requires the completed initial tables and AI label audit, network access to FRED and a permitted model endpoint. It builds the current analytical tables, runs experiments and persists the use-case results. Earlier experiments and corrected cells are retained in the export.
- **Project_Phase3_Final:** requires the completed analytical tables and read access for its analytical queries. Attach compute, run the `%pip` setup and Python restart cells, then execute the analysis cells in order. Keep `RUN_LIVE_AI = False` to use saved AI results. The last dashboard cell uses embedded HTML through `displayHTML()` and can run independently without SQL, Spark queries or new AI calls.

The [live Streamlit application](https://sec-financial-intelligence-7474657124361480.aws.databricksapps.com) provides another view of the results when its workspace resources are available.

For a separate raw-to-results rebuild, follow [RUN_ORDER.md](RUN_ORDER.md) and [ENVIRONMENT.md](ENVIRONMENT.md). The initial and Extended notebooks contain table-writing operations and historical experiments, so their entire cell sequences should not be rerun on the existing project database. The staged artifacts describe the controlled build sequence and its dependencies.

## Repository layout

```text
README.md
DATABASE.md
RUN_ORDER.md
ENVIRONMENT.md
notebooks/
    Project_Phase3.ipynb
    Project_Phase3_Extended.ipynb
    Project_Phase3_Final.ipynb
databricks/
    01_bronze_ingest/
    02_silver_clean/
    03_gold_build/
    04_secondary_data/
    05_modeling/
    06_ai_query/
    07_use_cases/
    08_dashboard_results_story/
```

Each of the eight folders has its own README, executable implementation and run instructions. The stage READMEs cover what was done, why it is needed, how we did it, what we tried, what worked and what did not, required inputs, outputs and how to reproduce the stage. These smaller stage notebooks are extracted from the original implementations, with guardrails and minor adaptations to make the intended dependencies explicit. The folder numbers describe the architecture; the actual execution order has cross-stage dependencies.

| Stage | Main purpose |
|---|---|
| [01 – Bronze](databricks/01_bronze_ingest/README.md) | Download SEC data, extract, load and check raw Delta tables. |
| [02 – Silver](databricks/02_silver_clean/README.md) | Clean filings, financial facts and notes. |
| [03 – Gold](databricks/03_gold_build/README.md) | Build comparable facts, labels and point-in-time predictors. |
| [04 – Secondary data](databricks/04_secondary_data/README.md) | Add FRED currency data and SEC-derived peer benchmarks. |
| [05 – Modeling](databricks/05_modeling/README.md) | Train, compare, diagnose and refine the predictive models. |
| [06 – AI query](databricks/06_ai_query/README.md) | Audit labels, extract events and build evidence-grounded reports. |
| [07 – Use cases](databricks/07_use_cases/README.md) | Produce the screening and anomaly-investigation datasets. |
| [08 – Results](databricks/08_dashboard_results_story/README.md) | Present the findings in the final notebook and Streamlit app. |

## What to run (and what not to run)

The first two notebooks contain the build and experiment history; the third consumes the resulting tables. For a separate build, follow the [13-step run order](RUN_ORDER.md) rather than running the three original notebooks indiscriminately: the AI audit must precede the revised Gold build, and the original screening tables must precede the size-aware refinement. The staged notebooks use the same literal catalog names and require a separate authorized workspace. The raw SEC and FRED downloads are part of the executable stages.

## Machine learning: design, experiments and refinement

We wanted the models to rank filings for review rather than classify companies as bankrupt. The chronological training period is October 2021–June 2023 (40,763 filings, 929 positives); the historical test period is July 2024–September 2025 (25,222 filings, 445 positives). A 365-day separation reduces leakage across target windows. We fit clipping, median imputation, missingness indicators and, for logistic regression, scaling on training data only. We used class weighting for the supervised methods, seed 42, and evaluated numeric, note-derived and enriched feature combinations.

| Algorithm | Why we tried it | Main configuration |
|---|---|---|
| Logistic regression (LR) | Interpretable baseline and screening model | Balanced classes, 1,000 iterations, standardized features |
| Random forest (RF) | Nonlinear relationships and interactions | 100 trees, max depth 10, minimum leaf 15, balanced subsample |
| Histogram gradient boosting (HGB) | Flexible nonlinear relationships | 100 iterations, 15 leaf nodes, learning rate 0.08, weighted training |
| Isolation forest (IF) | Unsupervised comparison | 100 trees, max samples 2,048, automatic contamination |

There are 14 experiments: 10 original chronological runs, two company-disjoint LR runs, and two exploratory size-aware LR refinements. The outcome is rare (1.76% positive in the historical test). An all-negative classifier would obtain 98.24% accuracy and capture no warnings, so average precision (AP), ROC-AUC and recall at a fixed 5% review budget are more meaningful for this task.

| Original temporal experiment | AP | ROC-AUC | Top-5% recall |
|---|---:|---:|---:|
| HGB Numeric | 0.09508 | 0.86151 | 26.97% |
| HGB Numeric+Text | 0.09247 | 0.86549 | 29.66% |
| RF Numeric+Text | 0.08935 | 0.87110 | 26.29% |
| HGB Enriched | 0.08729 | 0.86347 | 26.74% |
| RF Numeric | 0.08536 | 0.86249 | 28.76% |
| HGB Text | 0.06689 | 0.78492 | 27.87% |
| LR Enriched | 0.06425 | 0.83869 | 24.04% |
| LR Numeric+Text | 0.06216 | 0.83742 | 22.47% |
| LR Numeric | 0.05108 | 0.81968 | 14.38% |
| IF Numeric | 0.01593 | 0.44865 | 4.94% |

HGB Numeric gave the best AP (5.39 times the approximate random-ranking baseline), RF Numeric+Text gave the best ROC-AUC and HGB Numeric+Text gave the highest top-5% recall. Text and enrichment did not improve every algorithm, and IF performed below the random AP baseline. The company-disjoint runs remove all test CIKs from training; the remaining 8,772 training rows (602 positives) yielded AP 0.0575 for numeric LR and 0.0602 for enriched LR, both with 20.9% top-5% recall. These two results are retained in the saved metric table.

### Refining the screening model

Our initial enriched LR ranked American Airlines second and Starbucks third in the latest screening. Inspecting the reconstructed model contributions showed that large raw dollar liabilities were strongly influencing the ranking. Large companies naturally have large liabilities, so we tested two general alternatives without excluding individual companies: remove absolute-dollar features, or normalize applicable amounts by positive total assets.

| LR variant | AP | ROC-AUC | Top-5% recall | False positives above $1B assets |
|---|---:|---:|---:|---:|
| Original enriched (68 features) | 0.06425 | 0.83869 | 24.04% | 196 |
| Relative (49 features) | 0.06533 | 0.79929 | 25.39% | 12 |
| Asset-normalized (67 features) | 0.07059 | 0.81233 | 24.49% | 7 |

We selected asset-normalized LR for the interpretable screening workflow, not because it outperformed HGB on all metrics. It improves AP by about 9.9% over the original LR and lowers large-company false positives by 96.43%. American Airlines moved from rank 2 to 2,061 and Starbucks from 3 to 4,896. These illustrate the ranking behavior, not a confirmed change in either company's financial health. ROC-AUC decreased, the 21 historical positive cases above $1B were still missed within the top 5%, and the same test cohort was reused. This refinement is exploratory and needs untouched future validation. See the [modeling guide](databricks/05_modeling/README.md) for persisted artifacts and the corrected save implementation.

## AI-assisted financial analysis

We used native Databricks SQL `ai_query()` with `databricks-meta-llama-3-3-70b-instruct` for three substantive tasks, rather than a standalone chatbot demonstration.

| Experiment | What we tried | Result and contribution |
|---|---|---|
| Going-concern label audit | Compare a keyword rule with AI judgments of 45 selected disclosures | 15 disagreements informed the revised positive, negative and uncertain label rules. Disagreement is not a measured error rate. |
| Acquisition and borrowing extraction | Request EVENT, NO_EVENT or UNCLEAR and a supporting quotation for 48 selected notes | 48 responses parsed: 24 EVENT, 18 NO_EVENT, 6 UNCLEAR; 20 of 24 positive events had matching quotations. |
| Investigation reports | Combine numerical anomalies, dates, selected disclosures and evidence identifiers | Six saved reports (four automatic, two analyst questions); refined prompts emphasize reporting-period alignment and small comparison bases. |

The AI audit helped improve the prediction labels. Structured extraction provided additional evidence for unusual financial changes, and investigation reports connected those changes with disclosures. One event example contained a real quotation about an earlier debt issuance but misidentified the reporting period. We therefore refined temporal instructions and retain human review as part of the workflow. There is no independent human-labeled accuracy benchmark. The final notebook contains saved results and a disabled-by-default live SQL example. The Streamlit application uses the Databricks Model Serving SDK for live analyst questions. See the [AI guide](databricks/06_ai_query/README.md).

## Use-case findings

### Use Case 1 — Corporate early warning

The research question is whether available financial and note information can prioritize filings that precede a detected going-concern disclosure within 365 days. A regulator, auditor or risk analyst with limited review capacity can use the ranking to decide where to look first. The selected model combines numerical, textual and enriched features with asset normalization.

The historical screen prioritizes 1,262 of 25,222 filings and captures 109 of 445 detected future warnings (24.49% recall, 8.64% precision). There were 1,153 false positives, 336 false negatives and 23,624 true negatives. That is about 4.9 times the positive prevalence within a 5% review budget. Retrospective examples include Rivulet Entertainment (316 days), Defense Technologies International (74 days) and Spectral Capital (13 days); Envirotech Vehicles was missed. These are retrospective lead times, not alerts issued on those historical dates. The latest screen prioritizes 269 of 5,362 companies; its future outcomes remain unknown. Ranking scores are not calibrated bankruptcy probabilities.

### Use Case 2 — Financial anomaly investigation

We asked which financial movements are unusual and whether economic context, peer comparisons and the original disclosures help explain them. Our descriptive Gold analysis flagged 83,815 of 870,429 comparable year-over-year changes (9.63%), across 36,569 filings and 7,645 companies. Selected notes are available for 36,427 flagged filings (99.61%). The review queue uses a transparent heuristic to prioritize cases and links them to original financial evidence.

QXO illustrates why a large change deserves context: assets grew from about $20.5 million in 2023 to $5.1 billion in 2024, and relevant financing and acquisition disclosures help investigate the changes. The 2025 acquisition must not be treated as the cause of a 2024 change. Local Bounti also shows how small prior bases can produce very large percentage changes. We retained financial period information to distinguish historical comparative figures from the filing date.

| Dollar trend | Revenue outlier rate: FX policy detected | FX policy not detected |
|---|---:|---:|
| Stable | 5.56% | 9.64% |
| Strengthening | 5.85% | 10.33% |
| Weakening | 8.44% | 14.67% |

The observed rates are higher during dollar weakening in both groups. Policy detection is a text proxy, not direct FX exposure; this relationship is descriptive, not causal. Peer scores and the annual loss heatmap provide industry context, with incomplete coverage for financial year 2026. The practical result is a prioritized, evidence-linked investigation workflow rather than a fraud verdict. See [both use cases](databricks/07_use_cases/README.md) for the output datasets and case studies.

## Results presentation

The final notebook brings together pipeline counts, secondary-data integration, the ML scorecard, model refinement, AI evidence, both use cases and the independent saved-result audit. Its last Python cell renders a self-contained analytical dashboard with no additional data queries or AI inference. The separate Streamlit application provides an interactive company screening, review queue, financial evidence, Ask SEC AI, industry/currency and model comparison experience when the required Databricks resources are available. The source, configuration and deployment instructions are in [dashboard and results](databricks/08_dashboard_results_story/README.md).

## Reproducibility

The executed final notebook passed 62/62 saved-result checks, recalculated 12 temporal evaluations and reconstructed 91,752 logistic regression scores within the 1e-8 tolerance. These checks establish consistency of the saved results, not a new end-to-end rebuild. The standalone stage notebooks were syntax-checked, not executed as a separate build. The original legacy `model_table` creation cell is missing from the exports; the current point-in-time v2–v4 path is documented and its optional legacy comparisons are skipped if the old table is absent. A full exact recreation of all 44 tables is therefore not guaranteed. AI responses and public data may also change on a fresh run.

Access to the private repository and shared Databricks workspace must remain available to the instructor and TA through completion of grading. No credentials are stored intentionally in the documentation; authorized workspace access is required to execute queries.
