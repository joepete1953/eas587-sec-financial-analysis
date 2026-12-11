# Dashboard, results and story

## What was done and why it is necessary

Present the complete project story and evidence in the final notebook, with a self-contained dashboard and a separate Streamlit interface.

## Inputs required

The original three notebook exports, saved analytical Delta tables for read-only notebook queries, and authorized compute. The final dashboard cell alone uses embedded HTML and requires no table queries or model endpoint. The separate app uses a SQL warehouse and model-serving resource.

## How we did it, what we tried and what the stage produces

We built the final analytical story around our two original questions. The notebook contains the pipeline walkthrough, model comparisons, AI experiments, both use-case findings, and an independent saved-result audit. The Streamlit app adds a company-oriented interface with screening, review queue, company analysis, Ask SEC AI, industry and currency comparisons, model evaluation and pipeline information.

## Databricks workspace location

The three notebooks and the shared `sec-financial-intelligence-v3-1` app source folder are available under [`Workspace / Users / shreyasaravind56@gmail.com / Phase_3_submission`](https://dbc-b49c5dc7-c5a7.cloud.databricks.com/browse/folders/2153050414988727?o=7474657124361480). The live application is a separate Databricks Apps deployment; opening the source folder does not start the application.

## Dashboard artifacts

- [Project_Phase3_Final.ipynb](../../notebooks/Project_Phase3_Final.ipynb): the final story notebook, grouped with the other two project notebooks. This is the latest actual executed Databricks export, with all original outputs and the final rendered HTML dashboard preserved.
- `Dashboard_Cell.py`: the same self-contained dashboard code. It matches the last nonempty Python cell in the submitted final notebook. Run that existing cell alone if a fresh rendering is needed. It renders via Databricks `displayHTML()` and does not need Spark queries, a SQL warehouse or AI inference.
- [app/](app/): actual Streamlit application source, configuration and deployment instructions. [Live app](https://sec-financial-intelligence-7474657124361480.aws.databricksapps.com) when its workspace resources are available.

The dashboard includes Bronze, Silver, Gold, secondary data, all 14 ML experiments, the American Airlines/Starbucks size-aware refinement, the three AI experiments, both use cases and the 62-check reproducibility evidence. It is a saved analytical snapshot, not a live financial-data feed.

## Running this stage

For notebook review, follow the read-only instructions in [RUN_ORDER.md](../../RUN_ORDER.md). Keep live inference disabled unless intentionally demonstrating a single request. If only the dashboard is needed, execute just its Python cell; the existing saved HTML output is also included in the export as an executed Databricks output. The Streamlit deployment is optional for reviewing the same findings, and requires SQL warehouse and model-serving access. The app uses read-only SQL and session-local AI reports. Its resource configuration and exact code are in `app/`.

The final results are designed to assist analyst review. Ranking scores are not calibrated probabilities, and anomalies are not fraud determinations. The existing notebook shows successful and unsuccessful cases as well as the 62/62 saved audit checks.

## What worked and what did not

The final notebook saved 62/62 checks and the executed dashboard. App availability depends on the workspace and compute; the dashboard is a saved snapshot. GitHub may not render Databricks-specific HTML/widgets exactly. The original notebook results are preserved.

## Executable artifact and reproduction

[Project_Phase3_Final.ipynb](../../notebooks/Project_Phase3_Final.ipynb), [Dashboard_Cell.py](Dashboard_Cell.py) and [app/](app/). Follow the stage-specific run instructions above and the [complete run order](../../RUN_ORDER.md). The original executed notebooks are in [notebooks/](../../notebooks/).

**Where to review the original execution:** [Project_Phase3_Final.ipynb](../../notebooks/Project_Phase3_Final.ipynb) — Sections 0–6, Appendix and final dashboard at cell 51. The original files contain their saved outputs; the extracted build notebooks are not a second executed run.
