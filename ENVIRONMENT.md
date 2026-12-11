# Environment

We ran the project using Databricks-managed Spark and Unity Catalog Delta tables. The environment recorded in the executed notebook was Python 3.12.3, PySpark `4.3.0.dev0+databricks.connect.19.1`, NumPy 2.3.4, pandas 2.3.3, scikit-learn 1.7.2, Plotly 7.2.0 and Databricks SDK 0.122.0. Use the managed Spark runtime rather than installing a separate local PySpark.

For a fresh notebook session, install the same analytical packages in one cell:

```python
%pip install numpy==2.3.4 pandas==2.3.3 scikit-learn==1.7.2 plotly==7.2.0
```

Then run this in a separate cell and execute the analysis cells in order:

```python
dbutils.library.restartPython()
```

The final notebook already contains these cells. The build notebooks use `requests` for SEC and FRED downloads; install it if the runtime does not already provide it. Standard-library ZIP and file utilities handle extraction. Some original interactive development cells used `ipywidgets`; those are not required for the saved-results dashboard or final Streamlit app.

Running queries against the existing project database requires access to the shared workspace, serverless or other authorized notebook compute, and read permissions on the catalog, schemas and tables. For a new build, table creation and write permissions, volume access, network access to public data and a permitted model endpoint are required. The build notebooks use the literal `workspace` catalog and are guarded against accidental execution. Use a separate authorized workspace for rebuilding.

The app has its own [requirements](databricks/08_dashboard_results_story/app/requirements.txt) and [deployment instructions](databricks/08_dashboard_results_story/app/README.md). It uses a SQL warehouse resource and the `databricks-meta-llama-3-3-70b-instruct` endpoint. The SQL connection uses the viewer's forwarded authorization, while the app identity accesses the LLM. Never store tokens in Git.
