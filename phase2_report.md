# Phase 2 — Data Cleaning, Processing and Exploratory Analysis

**Project:** Scalable Analysis and Anomaly Detection in SEC Corporate Filings

**Course:** EAS 587 Data-Intensive Computing

**Team:** Joebin Peter Soosairaj and Shreyas Aravind

## 1. Executive Summary

We studied financial information from SEC company reports to understand how financial values change over time and where unusually large changes appear. We processed more than 65 million numerical records from 16 data archives and prepared a smaller dataset of 502,561 usable observations.

We found that some financial measures change much more than others. The median absolute year-over-year change was 11.0% for revenue and 90.8% for financing cash flow. Our statistical method marked about 9.7% of valid year-over-year comparisons as unusually large. We also found different flag rates across industries, including 11.9% in mining and 6.7% in retail. These results help us decide what needs closer investigation, but they do not prove financial misconduct.

## 2. Connection to Phase 1

Our Phase 1 plan was to study large SEC datasets and find useful patterns in company financial reports. For Phase 2, we focused on three questions.

1. Which financial measures change the most over time?
2. Can we automatically find unusually large financial changes?
3. Are flagged changes more common in some industries than in others?

We addressed these questions using financial facts from the SEC NUM table and filing information from SUB. The broader plan also includes written disclosures and larger-scale computing, but those were not part of the analysis presented here.

## 3. Data Cleaning and Processing

### Data source and profiling

We used 16 SEC Financial Statement and Notes archives covering 2024 Q4 through September 2026.

The raw NUM data contained 65,963,426 numerical records. SUB contained 198,395 filing records. We checked the columns, data types, missing values, repeated records and common values before cleaning.

For example, the raw NUM value field was missing in about 3.08% of rows. Fields such as `coreg` and `footnote` were mostly empty, but this did not always mean the data was wrong. Some fields are only filled in for particular reporting situations.

We also checked which financial concepts and filing types appeared most often. This helped us identify company-level financial numbers and avoid treating every detailed reporting segment as a separate company total.

### Cleaning steps

The main reduction in records is shown below.


| Cleaning step | Records remaining |
|---|---:|
| raw NUM | 65,963,426 |
| USD only | 51,905,820 |
| company-level primary values | 17,627,480 |
| core tags | 1,842,198 |
| comparable periods (balance sheet qtrs=0, flows qtrs=4) | 1,065,431 |
| 10-K / 10-Q filings | 897,101 |
| non-null numeric value | 892,060 |
| deduplicated on (cik, concept, ddate, qtrs) | 502,561 |
| dropped negative assets/liabilities | 502,561 |
| final processed | 502,561 |


We kept company-level values in US dollars and focused on 19 financial measures, including assets, revenue, debt, income and cash flow.

We kept suitable reporting periods from 10-K and 10-Q filings. Balance-sheet measures were treated as values at a reporting date, while flow measures used comparable reporting periods.

When the same company, financial measure, reporting date and period length appeared more than once, we kept the selected latest filing. We also checked data types and converted dates and financial values into usable formats.

The final dataset had no numeric parsing failures. We did not replace missing previous-year values with estimated numbers. Year-over-year changes were calculated only when a suitable earlier value was available.

We created extra columns for industry, transformed financial values, previous-year values, year-over-year changes and unusually large change flags.

### Working with large amounts of data

We did not load all 65 million records into one large pandas DataFrame. Instead, the pipeline used chunked reading, Parquet files and lazy Polars operations.

This allowed us to process the original files in manageable parts and save a much smaller dataset for analysis.

The processed data is saved as `data/processed/sec_financials_clean.parquet`. The Python pipeline can create the file again from the SEC source archives.

### Handling unusual values

We used a 3 × IQR rule to flag changes that were far outside the normal range for each financial measure.

We kept those values instead of deleting them because finding unusual financial changes is one of our research questions.

## 4. Exploratory Data Analysis

We used graphs to understand the cleaned dataset before drawing conclusions. We looked at filing patterns, reporting coverage, company sizes, relationships between financial values and differences across industries.

We used log scales for highly uneven company sizes, medians and quartiles for comparisons, and a resistant line with residuals for the assets-revenue relationship.


### Figure 1. Filing activity over time

![Figure 1. Filing activity over time](figures/fig01_filings_per_month.png)

**What we noticed**

The number of reports goes up and down during the year. The yearly reports (10-K) appear mostly around February and March. The quarterly reports (10-Q) have busy periods around November, May and August. We can see a similar pattern in both years.

**Limitations or unexpected findings**

We counted only reports that still have financial numbers in our cleaned dataset. This graph does not show every report sent to the SEC.


### Figure 2. Financial reporting coverage across industries

![Figure 2. Financial reporting coverage across industries](figures/fig02_coverage_by_industry.png)

**What we noticed**

Companies do not all report the same financial measures in our final dataset. Almost every company has an assets value, but some other measures are much less common. The pattern also changes across industries. This matters because a comparison can be misleading when one group has much less data than another.

**Limitations or unexpected findings**

A low percentage here means fewer companies have that measure in our cleaned data. It does not necessarily mean they failed to report it to the SEC. The 'Unknown' row means the industry could not be identified from our data.


### Figure 3. Distribution of company assets

![Figure 3. Distribution of company assets](figures/fig03_assets_log_distribution.png)

**What we noticed**

We found 6,521 companies with a positive assets value. The middle company had about $498.8 million in assets, but some companies were much larger than others. We used a log scale so we could see small and large companies together in the same graph.

**Limitations or unexpected findings**

For each company, we used its latest available assets value. A very low value may be worth checking, but the graph alone cannot tell us whether it is wrong.


### Figure 4. Assets, revenue and the residuals

![Figure 4. Assets, revenue and the residuals](figures/fig04_assets_vs_revenue_residuals.png)

**What we noticed**

We compared assets and revenue using 12,094 observations. In general, records with higher assets also tend to have higher revenue. The blue line has a slope of 1.061 after taking logs of both numbers. The graph on the right shows the difference between the actual revenue and what the line would suggest. Some smaller firms have quite large differences.

**Limitations or unexpected findings**

This does not mean having more assets automatically causes higher revenue. Industry and other factors can also matter, and some companies appear more than once in the data.


### Figure 5. Profit margins across industries

![Figure 5. Profit margins across industries](figures/fig05_net_margin_by_industry.png)

**What we noticed**

We compared 13,457 observations to see how profit margins change across industries. Profit margin tells us how much profit or loss a company has compared with its revenue. Some industries have a wider range than others, and many companies have negative margins, meaning they reported a loss.

**Limitations or unexpected findings**

To keep the boxes readable, the horizontal scale only shows margins from -100% to +60%. Some extreme values are outside that view. We have not deleted them from the dataset.


## 5. First Analytics Results

The first three research questions from Phase 1 are examined below. These are descriptive results based on the cleaned financial facts, not machine learning predictions.


**Research question 1 — Which measures change the most?**


### Figure 6. Year-over-year changes by financial measure

![Figure 6. Year-over-year changes by financial measure](figures/fig06_rq1_yoy_by_concept.png)

**What we noticed**

Revenue changed by about 11.0% in a typical year-over-year comparison, based on the middle value of the changes. Assets were similar at 11.5%. Financing cash flow changed much more, at 90.8%, and investing cash flow was also high at 80.7%. This tells us that usual changes look different depending on which financial measure we examine.

**Limitations or unexpected findings**

These percentages show how big a change was, not whether it went up or down. A very small number in the previous year can also make the percentage look unusually large.


**Research question 2 — Can we identify unusual changes?**


### Figure 7. Unusual financial changes

![Figure 7. Unusual financial changes](figures/fig07_rq2_outlier_flags.png)

**What we noticed**

We found 294,837 records where we could compare a financial value with the same period in the previous year. Of those, 28,733 were flagged as unusually large changes, or about 9.7%. Some financial measures have more flags than others. The second graph also suggests that flagged changes more often start from smaller previous-year values.

**Limitations or unexpected findings**

A flag is only a signal to look more closely. It does not tell us that a company made a mistake or committed fraud.


**Research question 3 — Do industries show different patterns?**


### Figure 8. Flagged financial changes across industries

![Figure 8. Flagged financial changes across industries](figures/fig08_rq3_flag_rate_by_industry.png)

**What we noticed**

The percentage of flagged changes is not the same across industries. Mining has the highest overall percentage in our data, at 11.9%, while retail has the lowest, at 6.7%. Even within one industry, the percentage changes depending on the financial measure we look at.

**Limitations or unexpected findings**

We left some boxes blank when there were fewer than 30 comparisons. A higher percentage of flags also does not automatically mean an industry has more accounting problems.


## 6. Dead Ends

Our earlier project work also included approaches that did not give us the results we needed.

### Using only three months of data

The earlier three-month working dataset contained about 63,858 cleaned observations. It was useful for testing the processing code, but it was too limited for comparing patterns across different reporting seasons. We expanded the data to 16 archives covering approximately two years and included 19 selected financial measures.

### Trying to download older data as individual monthly archives

An earlier attempt to download `2025_01_notes.zip` returned an HTTP 404 error. We found that older SEC data had to be accessed through quarterly archives instead of the monthly filename we had tried. We changed the download list to use quarterly and monthly packages where appropriate.

### Financial measures reported under different tags

Looking for only one revenue tag missed financial information reported under another revenue tag. We handled the two major revenue tags under one common Revenue concept. This also showed us that financial concepts can be harder to compare than they first appear.

## 7. Design Decisions

| Decision | Other approach considered | Reason |
|---|---|---|
| Read data in chunks and use Parquet | Load all records together | Keeps memory use manageable |
| Use USD values | Convert multiple currencies | Avoids introducing exchange-rate assumptions |
| Use company-level primary values | Include segment-level values | Helps avoid counting parts of a company as its total |
| Keep selected 10-K and 10-Q periods | Mix all available periods | Makes comparisons more consistent |
| Keep the selected latest filing for repeated keys | Keep every repeated value | Avoids counting repeated financial facts several times |
| Use log scales and medians | Rely only on raw values and averages | Large firms and extreme values can dominate ordinary summaries |
| Flag unusual changes instead of deleting them | Remove or cap them | The unusual changes are what we want to investigate |

These decisions made the data easier to compare, although they also reduced the number of financial records we could use. For example, limiting the analysis to US dollars means some foreign-currency records are not included.

## 8. Reproducibility Statement

We tested the original download, ingestion, profiling and cleaning pipeline using a separate clone of the project on a Mac with Python 3.13.7 and 16 GB RAM.

The repeat run processed all 16 selected SEC archives and reproduced the main cleaned dataset results: 502,561 rows, 20 columns, 294,837 year-over-year comparisons and 28,733 outlier flags.

The four recorded stages took approximately 229 seconds in total on that machine, excluding any later analytics execution. The observed peak memory was approximately 3.39 GiB.

We then integrated the analytics into `src/pipeline.py` and tested the `--analytics-only` option successfully. The eight figures and result tables were regenerated. The updated five-stage pipeline has not yet been checked in one uninterrupted run.

The README includes the setup instructions and commands needed to reproduce the work. The notebook contains the EDA investigations, figures and their explanations.

## 9. References

1. U.S. Securities and Exchange Commission. *Financial Statement and Notes Data Sets*. https://www.sec.gov/data-research/sec-markets-data/financial-statement-notes-data-sets

2. U.S. Securities and Exchange Commission. *Financial Statement and Notes Data Sets — Technical Documentation*. https://www.sec.gov/files/fsnds_2.pdf

3. Tukey, J. W. (1977). *Exploratory Data Analysis*. Addison-Wesley.

4. VanderPlas, J. (2016). *Python Data Science Handbook*. O'Reilly.
