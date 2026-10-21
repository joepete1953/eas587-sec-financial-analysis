# Scalable Analysis and Anomaly Detection in SEC Corporate Filings

This repository contains the semester project for EAS 587 – Data-Intensive Computing.

The project uses the U.S. Securities and Exchange Commission Financial Statement and Notes Data Sets to study changes in corporate financial health and unusual reporting patterns across companies and industries.

The SEC dataset contains both numerical financial information and textual disclosures from public company filings. We have worked on data access, cleaning and exploratory analysis in the first two phases. Later phases may include Apache Spark and machine learning for larger-scale analysis.

## Team Members

- Joebin Peter Soosairaj
- Shreyas Aravind

## Dataset

Primary dataset:

SEC Financial Statement and Notes Data Sets

Source:

https://www.sec.gov/data-research/sec-markets-data/financial-statement-notes-data-sets

The dataset contains eight related tables:

- SUB – filing and company information
- TAG – definitions of financial reporting tags
- DIM – reporting dimensions
- NUM – numerical financial facts
- TXT – textual disclosures
- REN – report rendering information
- PRE – presentation relationships
- CAL – calculation relationships

For Phase 1, a small sample from the January 2026 package is included in this repository. The full historical SEC dataset is not stored in GitHub because of its size.

## Project Structure


```text
eas587-sec-financial-analysis/
├── README.md
├── requirements.txt
├── research_plan.md
├── phase2_report.md
├── data/
│   ├── samples/
│   ├── raw/
│   ├── interim/
│   └── processed/
├── src/
│   ├── data_access.py
│   ├── data_sampling.py
│   ├── data_cleaning.py
│   ├── pipeline.py
│   └── analytics.py
├── notebooks/
│   └── phase2_analysis.ipynb
├── figures/
├── results/
└── presentation/
```

## Phase 2 — Cleaning and exploratory analysis

### What we completed

For Phase 2, we worked with 16 SEC Financial Statement and Notes archives covering October 2024 through September 2026.

We focused on numerical facts and filing information from the NUM and SUB tables. The goal was to prepare a consistent financial dataset and look at changes across companies and industries.

The processing run included:

- 65,963,426 raw numerical records
- 198,395 submission records
- 6,570 companies in the final sample
- 19 selected financial concepts
- 502,561 cleaned observations
- 294,837 year-over-year comparisons
- 28,733 statistical outlier flags

The pipeline creates the cleaned file at `data/processed/sec_financials_clean.parquet`. The file can be generated locally using the instructions below.

### Tools used

Python, pandas, Polars, PyArrow, NumPy, Matplotlib, Seaborn and Jupyter.

We used chunked reading and Parquet storage to avoid loading all raw SEC records into memory together. Lazy Polars operations were used during data profiling and preparation.

### Reproduce the complete workflow

Start with a fresh clone of this repository.

Create a Python environment and install the required packages.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run the main pipeline from the project root.

```bash
python -u src/pipeline.py
```

The pipeline downloads the selected SEC packages, ingests the NUM and SUB tables, profiles the raw data, applies the cleaning rules and generates the analysis figures.

The SEC data is downloaded from the official SEC source. An internet connection and enough local disk space are required.

If the processed Parquet file already exists, run only the analytics stage.

```bash
python -u src/pipeline.py --analytics-only
```

### Cleaning decisions

We kept USD-denominated company-level primary values for 19 selected financial concepts.

The analysis uses 10-K and 10-Q filings and comparable financial periods. Dates and numerical values were converted to suitable data types.

We removed duplicate company, concept, reporting-date and period-length combinations by retaining the selected latest filing.

Missing prior-year values were not filled with estimated figures. Year-over-year changes were calculated only when a suitable comparison was available.

We flagged unusually large changes using a 3 × IQR far-out rule. These observations were kept for further analysis rather than deleted.

### EDA and analytics

The Python analytics code is in `src/analytics.py`.

It creates eight figures:

1. Filing activity over time
2. Reporting coverage by industry
3. Distribution of total assets
4. Assets versus revenue, including residuals
5. Net profit margins across industries
6. Year-over-year changes by financial concept
7. Outlier flags and prior-year baseline effects
8. Outlier rates across industries and concepts

Figures are saved in `figures/`.

Numerical summaries are saved in `results/`.

Figure 1 counts filings represented in the cleaned financial dataset, not all filings submitted to the SEC.

Statistical outlier flags do not establish fraud, incorrect reporting or financial distress.

### Jupyter notebook

The notebook is available at:

`notebooks/phase2_analysis.ipynb`

It loads the processed dataset and walks through the data quality checks, exploratory analysis, figures and initial results.

Open it using Jupyter or execute it from the project root:

```bash
python -m jupyter nbconvert --to notebook --execute notebooks/phase2_analysis.ipynb --output phase2_analysis_executed.ipynb
```

The notebook expects the processed Parquet file to exist.

### Reproducibility check

A separate local clone was tested on a Mac with Python 3.13.7 and 16 GB RAM.

The original four-stage pipeline successfully downloaded and processed all 16 archives and reproduced the expected cleaned dataset.

The run completed successfully on the test machine. The peak memory was approximately 3.39 GiB. Detailed runtime measurements will be discussed in the Phase 2 report.

After integrating the analytics stage, the `--analytics-only` command was tested successfully and generated all eight figures.

The updated five-stage pipeline has not yet been tested in one uninterrupted execution.

### Current scope and limitations

This phase focuses on numerical financial records. Textual disclosures and distributed Spark-based analysis remain possible future work.

Some financial measures are not reported by every company. Percentage changes can also be unusually large when the prior-year value is small.

The findings are exploratory and should not be interpreted as evidence of accounting misconduct.

The full raw SEC dataset is not included in GitHub because of its size. The scripts provide the method for obtaining and rebuilding it.
