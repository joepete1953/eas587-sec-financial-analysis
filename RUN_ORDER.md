# Run order

The repository contains the three executed notebooks and a staged implementation for a separate rebuild. The original notebooks use the existing Databricks database; rebuilding from public data uses the staged artifacts in an isolated workspace. The original notebooks record our work, including experiments and earlier iterations; they are not a clean, idempotent three-file build script.

## A. Notebook dependencies and existing database

1. Open the [shared Phase 3 submission folder](https://dbc-b49c5dc7-c5a7.cloud.databricks.com/browse/folders/2153050414988727?o=7474657124361480) (`/Workspace/Users/shreyasaravind56@gmail.com/Phase_3_submission`). Confirm the workspace contains the three schemas and that your account can read them. See [DATABASE.md](DATABASE.md).
2. The three notebook exports are in [notebooks/](notebooks/): `Project_Phase3` creates the initial layers, `Project_Phase3_Extended` creates the current analytical tables, and `Project_Phase3_Final` reads those tables. All three preserve their saved outputs. Importing an export into Databricks does not require retraining models to inspect those outputs.
3. If running the final notebook’s analytical cells, attach authorized compute. Run the `%pip` setup cell, run the restart cell, then proceed from the independent session setup through the final appendix. The final notebook reads the existing Delta tables; it does not rebuild them. Keep `RUN_LIVE_AI = False` to use the saved AI results.
4. Run the last dashboard cell by itself if the embedded dashboard does not render. No queries or live AI calls are made by that cell.
5. Appendix A.4 reports the saved-result audit. In the submitted analytical run, 62 checks passed, 12 temporal metric sets were reproduced and 91,752 scores reconstructed. These are checks of the existing snapshot.

### How the original notebooks relate to the run order

`Project_Phase3` contains the initial ingestion, cleaning, descriptive Gold, legacy experiments and audit. `Project_Phase3_Extended` contains the revised/current implementation and intermediate write operations; it also includes historical failed attempts and a corrected persistence cell. `Project_Phase3_Final` consumes their saved tables and presents the completed analysis and verification. The final export contains its actual dashboard output. For the precise section-to-notebook mapping, see [README.md](README.md#how-the-three-notebooks-work-together).

## B. Rebuild the major stages from public data

Before starting, read [ENVIRONMENT.md](ENVIRONMENT.md). Use a separate authorized disposable Databricks workspace with a catalog named `workspace`; many extracted cells use that literal catalog. Do not enable the build guard in the existing project workspace. Import each staged `.ipynb` file, attach Spark compute, set up the dependencies, review the code and enable `ALLOW_BUILD=True` only after confirming isolation. Run a stage from the first cell to the last. Stop on any error, and inspect partially written tables before retrying. The raw ZIP download occurs in Step 1; nothing needs to be downloaded manually in advance if network access is allowed.

The sequence is intentionally not numerical by folder name. The initial AI audit feeds the revised Gold labels; the original models feed the use-case tables, which are needed for the size-aware refinement.

| Step | Artifact (relative to `databricks/`) | Inputs → outputs / check before continuing |
|---:|---|---|
| 1 | `01_bronze_ingest/01_Bronze_Ingest.ipynb` | Public SEC ZIP URLs → raw Volume, eight Delta tables. Configure an appropriate SEC contact User-Agent; check 28 packages and core counts. |
| 2 | `02_silver_clean/02_Silver_Clean.ipynb` | Bronze → typed `sub`, `num`, `txt`; verify form and fact coverage. |
| 3 | `03_gold_build/03A_Descriptive_Gold.ipynb` | Silver → `numeric_facts`, `text_features`; verify 19 concepts and descriptive anomaly counts. |
| 4 | `06_ai_query/06A_Going_Concern_Audit.ipynb` | Silver notes → `ai_gc_check` (45-note sample); requires endpoint access. |
| 5 | `03_gold_build/03B_Point_In_Time_Gold.ipynb` | Silver, text features, AI audit → revised candidates and `model_table_v2`; inspect label and cohort coverage. |
| 6 | `04_secondary_data/04_Secondary_Data.ipynb` | FRED CSV, v2 and Silver → FRED tables, peer benchmarks, v3 and v4; verify joins. |
| 7 | `06_ai_query/06B_Event_Extraction.ipynb` | Silver notes → event sample/raw/results (48); requires endpoint access. |
| 8 | `05_modeling/05A_Original_Experiments.ipynb` | v4 → 12 original evaluation metrics, stored predictions and LR feature effects. |
| 9 | `07_use_cases/07A_Use_Case_Datasets.ipynb` | Original predictions, Gold, FRED and AI events → original early-warning and UC2 tables, investigation queue. |
| 10 | `05_modeling/05B_Size_Aware_Refinement.ipynb` | v4, original model effects and UC1 v1 → six versioned size-aware results, including selected UC1 v2. |
| 11 | `06_ai_query/06C_Investigation_Reports.ipynb` | Investigation queue, financial facts and notes → four initial reports and question functions; live inference is nondeterministic. |
| 12 | `notebooks/Project_Phase3_Final.ipynb` (repository root path) | Saved analytical tables → read-only result verification and story; exact snapshot checks may differ in a new build. |
| 13 | `08_dashboard_results_story/app/` | SQL warehouse and LLM resources → optional Streamlit deployment; follow app README. |

### What to expect on a fresh build

The complete staged build has not been executed independently. The latest Extended export includes Step 27A (legacy table history available) and Step 27B (query history denied); this did not recover the missing creation SQL. We checked its code syntax and compared the documented stages with our actual executed notebooks. The original legacy `model_table` creation cell is missing; the current v2–v4 path reconstructs the features separately and makes the old comparison optional. A completely fresh database cannot be guaranteed to have the same 44 tables or reproduce the legacy experiments. The two later interactive AI reports are stored historical results, not deterministic fixtures. Public-source updates and AI output changes may also affect the results. Do not change expected values just to make the final audit pass; investigate any differences.

The size-aware refinement includes explicit assertions for the original cohort sizes and metrics. The final notebook also expects the exact saved table inventory and six saved reports, whereas a separate report build generates four initial reports. A separate build can therefore stop at a snapshot assertion or produce a different audit result. The staged code is intended to reconstruct the major current stages, not guarantee the identical December 11 snapshot. Do not disable assertions or invent missing reports to force a pass.

### Safe reruns

Bronze deletes each package's prior rows before appending, which is not atomic across tables. Silver and descriptive Gold overwrite their outputs. Most later stages require new destination names or skip existing outputs. AI and app operations may require live service quotas. Use the submitted database for review, not for experimenting with these writes.
