# AI query – label review, events and investigations

## What was done and why it is necessary

Use AI to improve disclosure-label review, identify potentially relevant financial events and interpret numerical anomalies with supporting evidence.

## Inputs required

Silver selected notes for audit/extraction, plus the Gold financial facts, investigation queue, relevant notes and event results for reports. Hosted `databricks-meta-llama-3-3-70b-instruct` endpoint permission and Spark SQL required for new calls.

## How we did it, what we tried and what the stage produces

## Why we used AI
Use hosted Meta Llama 3.3 70B Instruct inside Databricks SQL to audit noisy labels, extract acquisition/new borrowing events, and ground analyst explanations in selected financial evidence.

## What we tried
Initial yes/no connectivity test → 45-note stratified going-concern audit (`EXISTS`, `NOT_EXISTS`, `UNCLEAR`) → revised explicit/negation/uncertainty rule (section 03B). The original audit found 15 rule–AI disagreements among the 45 notes; AI was treated as a review aid, not ground truth. Then sampled 48 acquisition/borrowing notes, 24 per event, using keyword-positive/negative groups. Structured outputs contain classification and evidence quote. 48/48 parsed, 24 EVENT, 18 NO_EVENT, 6 UNCLEAR, 9 AI-only events, 20/24 positive quotes matched. A valid quote is not semantic accuracy.

Investigation engine retrieves numerical anomalies, current context, historical observations and relevant note tags. Prompts require evidence IDs, unresolved issues, and no fraud accusation; a later prompt strengthens period alignment and small-base rules. Four automatic reports plus two analyst questions are saved (six rows). QXO illustrates why 2024 financing and 2025 acquisition must not be conflated. The application uses the Model Serving API instead of SQL ai_query for interactive questions; both are implemented. Raw references remain in audit view and readable financial labels in the UI.

## Running the three AI notebooks
`06A_Going_Concern_Audit.ipynb` (original notebook export indices 30–31) after Silver, before 03B: `ai_gc_check` 45. `06B_Event_Extraction.ipynb` (extended Step 6) after Silver and before 07A: `ai_event_sample`, `ai_event_raw`, `ai_event_results` (48). `06C_Investigation_Reports.ipynb` (extended Steps 11–14) after 07A: `investigation_ai_reports_v1` (initial four reports); later interactive runs created two more. Original interactive implementation in extended cells 19–24. Run the staged notebooks in the isolated build workspace only, with the guard enabled and the required endpoint available. AI calls need endpoint permissions, may consume quota, and are nondeterministic. Historical interactive reports are preserved as saved results; new inference is not needed to reproduce the displayed snapshot. Final notebook Section 4 contains the saved results; optional single live inference is disabled by default. Manual semantic validation, complete disclosures and independent labeled event benchmark remain future work.

[Return to run order](../../RUN_ORDER.md)

## What worked and what did not

All 48 event responses parsed; 20/24 EVENT quotes matched. A matched quote can refer to a wrong reporting period, so prompts were refined and results require review. The six historical saved reports are not deterministic fresh-run outputs.

## Executable artifact and reproduction

[06A_Going_Concern_Audit.ipynb](06A_Going_Concern_Audit.ipynb), [06B_Event_Extraction.ipynb](06B_Event_Extraction.ipynb) and [06C_Investigation_Reports.ipynb](06C_Investigation_Reports.ipynb). Follow the stage-specific run instructions above and the [complete run order](../../RUN_ORDER.md). The original executed notebooks are in [notebooks/](../../notebooks/).

**Where to review the original execution:** [Project_Phase3_Extended.ipynb](../../notebooks/Project_Phase3_Extended.ipynb) — Step 6 and Steps 11–15; initial audit in Project_Phase3 cells 30–31. The original files contain their saved outputs; the extracted build notebooks are not a second executed run.
