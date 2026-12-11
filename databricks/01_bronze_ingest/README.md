# Bronze ingest – downloading the SEC data

## What was done and why it is necessary

Download and preserve all 28 SEC packages as raw Delta data before any filtering. The raw layer is needed for traceability and for rebuilding the cleaned layers.

## Inputs required

Public SEC ZIP packages, access to the SEC download host, an appropriate contact User-Agent, Databricks Spark compute, and permission to create `workspace.sec_bronze`, its `raw` Volume and Delta tables. No existing Bronze data is required.

## How we did it, what we tried and what the stage produces

This is the beginning of the pipeline, including the download. We use the [SEC Financial Statement and Notes Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-notes-data-sets) rather than assuming the Bronze tables already exist.

`01_Bronze_Ingest.ipynb` downloads, extracts and loads the data. The first test used `2022q3_notes.zip`; after checking its filing IDs, forms and numeric coverage, we processed the other packages. The SEC changed its package naming after 2025 Q3, so we switched to monthly names. In total, we loaded 16 quarterly and 12 monthly packages, covering October 2021–September 2026.

## How the loader works

1. Create `workspace.sec_bronze` and the `raw` Volume under it.
2. Fetch each ZIP from `https://www.sec.gov/files/dera/data/financial-statement-notes-data-sets/<package>_notes.zip` using a valid contact User-Agent and streamed HTTP download.
3. Extract to `/Volumes/workspace/sec_bronze/raw/<package>/`, read the tab-separated files with Spark, keep the source columns as strings and attach `_source_package` and `_loaded_at`.
4. Load the files into Delta tables. If a package is already present, delete the rows for that package before appending its new rows. Remove the temporary extracted package directory after a successful load.
5. Inspect package counts, filing accession IDs, forms, currency units, durations, dimensions and going-concern notes. The raw data is preserved in Delta rather than in permanent ZIP files.

| Output | Saved row count / purpose |
|---|---|
| `sec_bronze.sub` | 500,931 submissions |
| `sec_bronze.num` | 160,237,275 numeric records |
| `sec_bronze.txt` | 26,619,456 text records |
| `tag`, `dim`, `ren`, `cal`, `pre` | Additional original SEC tables |

## Running this stage

Follow [the run order](../../RUN_ORDER.md) and [environment setup](../../ENVIRONMENT.md). In a separate authorized workspace, import the notebook, attach compute, verify the catalog is isolated, enable `ALLOW_BUILD`, and replace `YOUR_NAME YOUR_EMAIL` with an appropriate SEC contact User-Agent. Run the cells in order; the notebook contains the actual download function and package sequence. It does not need pre-existing Bronze data. Check the final package and table inventory before moving on to Silver. Stop if a package fails; a delete/append is not atomic across all eight tables.

The existing database already contains the downloaded and loaded packages; do not re-download or overwrite its tables. The original implementation is in `notebooks/Project_Phase3.ipynb` (initial download and Bronze cells); the final notebook shows the saved raw counts and package coverage.

## What worked and what did not

The 2022 Q3 sample established the loader. Quarterly names for late 2025/2026 did not match the available monthly packages, so we changed the package sequence. Core coverage checks confirmed all 28 packages in the saved database; package delete/append is not atomic across eight tables.

## Executable artifact and reproduction

[01_Bronze_Ingest.ipynb](01_Bronze_Ingest.ipynb). Follow the stage-specific run instructions above and the [complete run order](../../RUN_ORDER.md). The original executed notebooks are in [notebooks/](../../notebooks/).

**Where to review the original execution:** [Project_Phase3.ipynb](../../notebooks/Project_Phase3.ipynb) — cells 2–13. The original files contain their saved outputs; the extracted build notebooks are not a second executed run.
