# SEC Financial Intelligence – Streamlit V3.1

This folder contains the application used in the project. It reads the existing Silver and Gold tables and presents the results; it does not train or replace models. The live application uses Databricks Apps, a SQL warehouse resource and a hosted Llama endpoint.

## Review

Open https://sec-financial-intelligence-7474657124361480.aws.databricksapps.com when available. The viewer needs the appropriate warehouse and table permissions. The app uses the viewer's forwarded authorization (`sql:restricted-query`) for SQL and the app identity for model inference. Resources `sql-warehouse` (CAN_USE) and `llm` (CAN_QUERY) must be configured; `app.yaml` maps them to environment variables. The endpoint is `databricks-meta-llama-3-3-70b-instruct`. No credentials should be saved in source code. AI reports produced in the app are session-local.

The shared application source folder can be found under [`Workspace / Users / shreyasaravind56@gmail.com / Phase_3_submission`](https://dbc-b49c5dc7-c5a7.cloud.databricks.com/browse/folders/2153050414988727?o=7474657124361480) → `sec-financial-intelligence-v3-1`. This shared location is not a claim that the running deployment has been repointed to it. Use the active deployment source path when deploying.

## Deploy only if needed

Use the existing authorized Databricks CLI profile and the project's active workspace source path. From this directory:

```bash
databricks sync . /Workspace/Users/<your-account>/sec-financial-intelligence-v3-1 --profile SEC
databricks apps deploy sec-financial-intelligence --source-code-path /Workspace/Users/<your-account>/sec-financial-intelligence-v3-1 --profile SEC
```

Replace `<your-account>` with the correct authorized workspace owner. Inspect deployment status and verify authorized access. A previously deployed app may stop because of workspace/account limits; its current availability and user permissions need to be checked in the workspace. Do not redeploy just to review the project: the final notebook has a self-contained dashboard backup.
