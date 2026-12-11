# Silver clean

## What was done and why it is necessary

Make filings and observations comparable before building analytical features.

## Inputs required

All eight Bronze tables available; this stage reads `sub`, `num` and `txt`, using `adsh` to match eligible filings. Requires Spark and schema/table write permission in an isolated build.

## How we did it, what we tried and what the stage produces

The raw SEC data contains many forms, units and dimensional breakdowns that do not compare directly. We made a separate cleaned layer so that the raw tables remain available for checking source records.

We cast identifiers and dates to usable types, kept 10-K and 10-Q filings and their amendments, joined facts using `adsh`, and retained consolidated USD values with no dimensions or co-registrants and durations of 0–4 quarters. For disclosures, we selected 13 note types, removed markup and excess whitespace, and retained up to 6,000 characters of text with the original text length. Missing numeric values stay null. The first form filter excluded amendments; including them was an important correction. The restrictions improve comparability but exclude segment and alternate-unit information, and the text is not the entire filing.

| Input | Output | Saved rows |
|---|---|---:|
| Bronze `sub` | `workspace.sec_silver.sub` | 125,887 |
| Bronze `num` + eligible filings | `workspace.sec_silver.num` | 46,383,488 |
| Bronze `txt` + eligible filings | `workspace.sec_silver.txt` | 492,859 |

## Running this stage

After Bronze has completed, run `02_Silver_Clean.ipynb` in the separate build workspace. Attach compute, enable its build guard only after confirming isolation, and execute top to bottom. It creates/replaces Silver outputs, so do not execute against the submitted tables. Check the counts and form mix before moving to Gold. The code is extracted from the final cleaning steps in `Project_Phase3.ipynb`; the final story notebook contains the saved evidence and a read-only transformation example.

[Run order](../../RUN_ORDER.md)

## What worked and what did not

The initial form filter missed amendments; including them improved coverage. Consolidated USD filtering and selected notes make comparisons more consistent, but exclude segment details and full-text coverage.

## Executable artifact and reproduction

[02_Silver_Clean.ipynb](02_Silver_Clean.ipynb). Follow the stage-specific run instructions above and the [complete run order](../../RUN_ORDER.md). The original executed notebooks are in [notebooks/](../../notebooks/).

**Where to review the original execution:** [Project_Phase3.ipynb](../../notebooks/Project_Phase3.ipynb) — cells 15–18 and 20–22. The original files contain their saved outputs; the extracted build notebooks are not a second executed run.
