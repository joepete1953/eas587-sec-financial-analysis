# Secondary data and industry context

## What was done and why it is necessary

Add economic and industry context to financial changes and extend the modeling feature set.

## Inputs required

`model_table_v2`, Silver financial observations, public FRED CSV, requests/pandas and Spark. No FRED API key is used.

## How we did it, what we tried and what the stage produces

The external data is the [FRED Nominal Broad U.S. Dollar Index (DTWEXBGS)](https://fred.stlouisfed.org/series/DTWEXBGS). We chose it because broad exchange-rate movements may help explain changes in reported financial values. The industry peer benchmarks are derived from our SEC data, not a separate external source.

The notebook requests the public CSV for `DTWEXBGS` from 2019-01-01 through 2026-09-30, cleans dates and values, calculates monthly averages, minima, maxima and observation counts, and derives one-, three- and twelve-month changes plus within-month range. Rows without complete lagged features are dropped. A three-month change above +2% is strengthening; below −2% is weakening; otherwise it is stable. We join the index from two months before the filing month to avoid using future information. All 121,885 model rows matched.

For industry context, we compare current ratio, liabilities/assets, cash/liabilities, equity ratio, return on assets and net margin against previous-quarter sector medians and interquartile ranges. We require at least 20 valid peers per ratio and at least two available ratios to score a filing. The saved results contain 1,387 peer groups and 101,306 scored filings (83.12%).

| Output | Saved evidence |
|---|---|
| `fred_usd_daily`, `fred_usd_monthly` | 1,935 daily rows and 81 monthly observations |
| `model_table_v3` | Currency-enriched model table |
| `industry_peer_benchmarks` | Prior-quarter benchmark statistics |
| `model_table_v4` | 121,885 filings, 106 columns |

This context is useful for both use cases, particularly the currency and industry comparisons in the second use case. We tested enriched model features as well; they did not improve every algorithm. FX policy detection is a text proxy, not a direct measure of currency exposure, and the observed relationships are not causal estimates.

## Running this stage

After 03B, run `04_Secondary_Data.ipynb` in the isolated build workspace, with network access to FRED and Silver/v2 available. Enable the build guard and execute the two implementation blocks in order: FRED integration, then peer scoring. Check join coverage, benchmark counts and the final v4 schema. The original code is in `Project_Phase3_Extended.ipynb`, Steps 4 and 5. The final notebook shows the existing secondary-data outputs.

[Run order](../../RUN_ORDER.md)

## What worked and what did not

Lagged FRED features matched all model filings; prior-quarter peers covered 83.12%. Enriched features did not improve every algorithm, and the currency association does not establish causation.

## Executable artifact and reproduction

[04_Secondary_Data.ipynb](04_Secondary_Data.ipynb). Follow the stage-specific run instructions above and the [complete run order](../../RUN_ORDER.md). The original executed notebooks are in [notebooks/](../../notebooks/).

**Where to review the original execution:** [Project_Phase3_Extended.ipynb](../../notebooks/Project_Phase3_Extended.ipynb) — Steps 4–5, cells 6–7. The original files contain their saved outputs; the extracted build notebooks are not a second executed run.
