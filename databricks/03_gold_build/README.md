# Gold build

## What was done and why it is necessary

Create comparable descriptive facts for anomaly investigation and a distinct filing-time feature set for prediction. This separation avoids using subsequently filed comparisons in historical predictors.

## Inputs required

Silver `sub`, `num`, `txt`; 03A produces `numeric_facts` and `text_features`. The revised label build (03B) follows the 06A audit and consumes `ai_gc_check`. Requires Spark and write access. Legacy `model_table` is optional for the staged comparison, not for the current v2–v4 build.

## How we did it, what we tried and what the stage produces

We built two types of Gold data because the needs of our use cases are different. The descriptive tables let us compare financial history using the latest filed comparative values. The prediction model needs features known at the filing date, so it uses a separate point-in-time dataset.

## Descriptive Gold (03A)

Map 20 XBRL tags to 19 financial concepts, choose primary values, keep balance-sheet snapshots (`qtrs=0`) and annual-duration flows (`qtrs=4`), and retain the latest comparable observation for each company, concept, date and duration. Negative assets and liabilities are excluded. Match dates one year apart and calculate `(current - prior) / abs(prior)`; a zero prior produces a null change. Values outside the concept's Q1 − 3 IQR or Q3 + 3 IQR are flagged. We also prepare text features from selected notes, including lengths, policy indicators and debt-related terms.

The saved `numeric_facts` table has 1,163,994 rows, 870,429 comparable changes and 83,815 outliers. `text_features` provides filing-level text information for the model.

## Point-in-time Gold (03B)

The first keyword label was too broad. After inspecting the 45-note AI audit, we refined positive, negative and uncertain going-concern labels; explicit negation must not be treated as doubt. Unresolved labels are kept null. The prediction target is a detected positive disclosure in days 1–365 following the anchor filing. We require an observable follow-up window and exclude current positives and unresolved targets from the modeling cohort.

The feature reconstruction uses anchor-filing information and prior information available at that time. This prevents later comparative filings from leaking into the historical predictors, although some financial facts are less complete. The outputs are `gc_filing_candidates_v2` and `model_table_v2` (121,885 rows). Stage 04 adds FRED and peer data to produce v3 and v4.

## Running this stage

1. After Silver, run `03A_Descriptive_Gold.ipynb` to create `numeric_facts` and `text_features`.
2. Run `06_ai_query/06A_Going_Concern_Audit.ipynb` before 03B. The audit informs the revised label analysis.
3. Run `03B_Point_In_Time_Gold.ipynb`, which uses the saved/rebuilt label audit, Silver and text features. Check the revised labels, observable targets and model row count before Stage 04.

All build steps require an isolated authorized workspace and enabled build guard. The original legacy `model_table` exists in the team's database, but its creation cell is not in the available exports. The current v2 reconstruction is present; the legacy comparison is optional in the staged code. This is why a fully identical fresh rebuild of the 44-table snapshot has not been established. The final notebook reads the saved tables and documents the current results.

[Run order](../../RUN_ORDER.md)

## What worked and what did not

The early keyword rule included negated statements; the revised rule handles explicit doubt, negation and uncertainty. The latest Extended notebook confirms the legacy table exists but the query-history permission denied recovery of its creation SQL. Current model features are rebuilt from Silver; exact legacy recreation remains unverified.

## Executable artifact and reproduction

[03A_Descriptive_Gold.ipynb](03A_Descriptive_Gold.ipynb) and [03B_Point_In_Time_Gold.ipynb](03B_Point_In_Time_Gold.ipynb). Follow the stage-specific run instructions above and the [complete run order](../../RUN_ORDER.md). The original executed notebooks are in [notebooks/](../../notebooks/).

**Where to review the original execution:** [Project_Phase3.ipynb](../../notebooks/Project_Phase3.ipynb) — cells 19 and 23; Extended Steps 2A–3. The original files contain their saved outputs; the extracted build notebooks are not a second executed run.
