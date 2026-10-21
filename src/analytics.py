from pathlib import Path
import numpy as np
import pandas as pd
import polars as pl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data/processed/sec_financials_clean.parquet"
FIG_DIR = ROOT / "figures"
RESULTS_DIR = ROOT / "results"

FIG_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid")


def figure1_filings(df):
    print("\nGenerating Figure 1: Filing activity")

    # Count unique filings present in the cleaned dataset.
    monthly = (
        df.select("adsh", "form", "filed")
        .drop_nulls()
        .unique(subset=["adsh"])
        .with_columns(
            pl.col("filed").dt.truncate("1mo").alias("month"),
            pl.when(pl.col("form").str.starts_with("10-K"))
              .then(pl.lit("10-K"))
              .when(pl.col("form").str.starts_with("10-Q"))
              .then(pl.lit("10-Q"))
              .otherwise(pl.lit("Other"))
              .alias("form_type")
        )
        .filter(pl.col("form_type").is_in(["10-K", "10-Q"]))
        .group_by("month", "form_type")
        .agg(pl.len().alias("filings"))
        .sort("month")
        .to_pandas()
    )

    monthly["month"] = pd.to_datetime(monthly["month"])
    monthly = monthly[
        (monthly["month"] >= "2024-10-01") &
        (monthly["month"] < "2026-10-01")
    ].copy()

    if monthly.empty:
        raise ValueError("No filing dates found in the selected window.")

    monthly["cycle"] = np.where(
        monthly["month"] < "2025-10-01",
        "2024-2025", "2025-2026"
    )

    order = [10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    labels = ["Oct", "Nov", "Dec", "Jan", "Feb", "Mar",
              "Apr", "May", "Jun", "Jul", "Aug", "Sep"]

    monthly["position"] = monthly["month"].dt.month.map(
        {m: i for i, m in enumerate(order)}
    )

    monthly.to_csv(
        RESULTS_DIR / "eda_filings_per_month.csv", index=False
    )

    fig, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True)

    for ax, form in zip(axes, ["10-Q", "10-K"]):
        subset = monthly[monthly["form_type"] == form]

        for cycle, group in subset.groupby("cycle"):
            group = group.sort_values("position")
            ax.plot(
                group["position"], group["filings"],
                marker="o", label=cycle
            )

        ax.set_title(f"{form} filing activity")
        ax.set_ylabel("Unique filings")
        ax.legend()

    axes[1].set_xticks(range(12), labels)
    axes[1].set_xlabel("Month")
    fig.suptitle("SEC filings represented in the cleaned dataset")
    plt.tight_layout()
    plt.savefig(
        FIG_DIR / "fig01_filings_per_month.png",
        dpi=160, bbox_inches="tight"
    )
    plt.close(fig)

    print("Figure 1 saved successfully")


def figure2_coverage(df):
    print("\nGenerating Figure 2: Industry coverage")

    companies = (
        df.group_by("sic_division", "concept")
        .agg(pl.col("cik").n_unique().alias("companies"))
    )

    totals = (
        df.group_by("sic_division")
        .agg(pl.col("cik").n_unique().alias("total"))
    )

    coverage = (
        companies.join(totals, on="sic_division")
        .with_columns(
            (100 * pl.col("companies") / pl.col("total"))
            .alias("coverage_pct")
        )
        .to_pandas()
    )

    coverage.to_csv(
        RESULTS_DIR / "eda_coverage_by_industry.csv", index=False
    )

    matrix = coverage.pivot(
        index="sic_division",
        columns="concept",
        values="coverage_pct"
    ).fillna(0)

    plt.figure(figsize=(15, 7))
    sns.heatmap(
        matrix, annot=True, fmt=".0f",
        cmap="Blues", vmin=0, vmax=100,
        cbar_kws={"label": "Companies reporting (%)"}
    )

    plt.title("Financial reporting coverage by industry")
    plt.xlabel("Financial concept")
    plt.ylabel("Industry")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(
        FIG_DIR / "fig02_coverage_by_industry.png",
        dpi=160, bbox_inches="tight"
    )
    plt.close()

    print("Figure 2 saved successfully")




def figure3_assets(df):
    print("\\nGenerating Figure 3: Asset distribution")

    # Keep the most recent total-assets observation per company.
    assets = (
        df.filter(pl.col("concept") == "Assets")
        .sort("ddate", descending=True)
        .unique(subset=["cik"], keep="first", maintain_order=True)
        .select("cik", "value")
        .to_pandas()
    )

    values = assets.loc[assets["value"] > 0, "value"]
    if values.empty:
        raise ValueError("No positive assets found.")

    log_assets = np.log10(values)
    q1, median, q3 = np.percentile(values, [25, 50, 75])

    summary = pd.DataFrame([{
        "companies": len(values),
        "mean_assets": values.mean(),
        "median_assets": median,
        "q1_assets": q1,
        "q3_assets": q3,
        "companies_under_100k": int((values < 100000).sum())
    }])

    summary.to_csv(RESULTS_DIR / "eda_assets_summary.csv", index=False)

    plt.figure(figsize=(11, 6))
    plt.hist(log_assets, bins=60, alpha=0.85)

    plt.axvline(np.log10(median), linewidth=2,
                label="Median assets")
    plt.axvline(np.log10(q1), linestyle="--",
                label="25th and 75th percentiles")
    plt.axvline(np.log10(q3), linestyle="--")

    plt.title("Distribution of company total assets")
    plt.xlabel("Total assets (log10 USD)")
    plt.ylabel("Number of companies")
    plt.legend()
    plt.tight_layout()

    plt.savefig(FIG_DIR / "fig03_assets_log_distribution.png",
                dpi=160, bbox_inches="tight")
    plt.close()

    print(f"Companies with positive assets: {len(values):,}")
    print(f"Median assets: \\${median:,.0f}")
    print("Figure 3 saved successfully")


def build_wide_data(df):
    # Put financial concepts into separate columns so that
    # revenue, assets and net income can be compared.
    wide = df.pivot(
        on="concept",
        index=["cik", "ddate"],
        values="value",
        aggregate_function="first"
    )

    company_info = (
        df.sort("filed", descending=True)
        .unique(subset=["cik"], keep="first")
        .select("cik", "name", "sic_division")
    )

    return wide.join(company_info, on="cik", how="left").to_pandas()


def resistant_line(x, y):
    # Tukey-style resistant line using medians of three groups.
    order = np.argsort(x)
    x = np.asarray(x)[order]
    y = np.asarray(y)[order]

    n = len(x)
    if n < 9:
        raise ValueError("Too few observations for resistant line.")

    left = slice(0, n // 3)
    middle = slice(n // 3, n - n // 3)
    right = slice(n - n // 3, n)

    xl, xm, xr = [np.median(x[s]) for s in (left, middle, right)]
    yl, ym, yr = [np.median(y[s]) for s in (left, middle, right)]

    if xr == xl:
        raise ValueError("Cannot calculate resistant-line slope.")

    slope = (yr - yl) / (xr - xl)
    intercept = np.mean([
        yl - slope * xl,
        ym - slope * xm,
        yr - slope * xr
    ])

    return intercept, slope


def figure4_relationship(wide):
    print("\\nGenerating Figure 4: Revenue vs assets")

    data = wide.dropna(subset=["Assets", "Revenue"]).copy()
    data = data[(data["Assets"] > 0) & (data["Revenue"] > 0)]

    x = np.log10(data["Assets"].to_numpy())
    y = np.log10(data["Revenue"].to_numpy())

    intercept, slope = resistant_line(x, y)

    residuals = y - (intercept + slope * x)
    robust_sd = 1.4826 * np.median(
        np.abs(residuals - np.median(residuals))
    )

    pd.DataFrame([{
        "observations": len(data),
        "slope": slope,
        "intercept": intercept,
        "robust_residual_sd": robust_sd
    }]).to_csv(RESULTS_DIR / "eda_revenue_assets_fit.csv", index=False)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

    axes[0].hexbin(x, y, gridsize=60, bins="log", mincnt=1)
    xs = np.linspace(x.min(), x.max(), 100)
    axes[0].plot(xs, intercept + slope * xs,
                 linewidth=2, label=f"Resistant line: slope {slope:.2f}")

    axes[0].set_title("Revenue versus total assets")
    axes[0].set_xlabel("Assets (log10 USD)")
    axes[0].set_ylabel("Revenue (log10 USD)")
    axes[0].legend()

    axes[1].hexbin(x, residuals, gridsize=60,
                   bins="log", mincnt=1)
    axes[1].axhline(0, linewidth=2)

    axes[1].axhline(2 * robust_sd, linestyle="--")
    axes[1].axhline(-2 * robust_sd, linestyle="--")

    axes[1].set_title("Residual analysis")
    axes[1].set_xlabel("Assets (log10 USD)")
    axes[1].set_ylabel("Residual (log10 revenue)")

    fig.suptitle("Relationship between company assets and revenue")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig04_assets_vs_revenue_residuals.png",
                dpi=160, bbox_inches="tight")
    plt.close()

    print(f"Observations: {len(data):,}")
    print(f"Resistant-line slope: {slope:.3f}")
    print("Figure 4 saved successfully")


def figure5_margins(wide):
    print("\\nGenerating Figure 5: Net margins by industry")

    data = wide.dropna(subset=["Revenue", "NetIncome"]).copy()
    data = data[
        (data["Revenue"] > 0) &
        (data["sic_division"].notna()) &
        (data["sic_division"] != "Unknown")
    ]

    data["net_margin"] = (
        100 * data["NetIncome"] / data["Revenue"]
    )

    summary = data.groupby("sic_division")["net_margin"].agg(
        count="size",
        median="median",
        q1=lambda s: s.quantile(0.25),
        q3=lambda s: s.quantile(0.75)
    ).sort_values("median", ascending=False)

    summary.to_csv(
        RESULTS_DIR / "eda_net_margin_by_industry.csv"
    )

    plt.figure(figsize=(12, 7))
    sns.boxplot(
        data=data,
        x="net_margin",
        y="sic_division",
        order=summary.index.tolist(),
        showfliers=False
    )

    plt.axvline(0, linestyle="--")
    plt.xlim(-100, 60)
    plt.title("Net profit margins across industries")
    plt.xlabel("Net income / revenue (%)")
    plt.ylabel("Industry")
    plt.tight_layout()

    plt.savefig(FIG_DIR / "fig05_net_margin_by_industry.png",
                dpi=160, bbox_inches="tight")
    plt.close()

    print(f"Observations: {len(data):,}")
    print("Figure 5 saved successfully")


def prepare_yoy(df):
    # Use the YoY changes already calculated by data_cleaning.py.
    yoy = (
        df.filter(pl.col("yoy_change").is_not_null())
        .select("cik", "adsh", "name", "sic_division", "concept",
                "ddate", "prior_value", "value",
                "yoy_change", "yoy_outlier")
        .to_pandas()
    )
    yoy["abs_yoy"] = 100 * yoy["yoy_change"].abs()
    return yoy


def figure6_rq1(yoy):
    print("\nGenerating Figure 6: Financial changes")

    summary = (
        yoy.groupby("concept")["abs_yoy"]
        .describe(percentiles=[0.25, 0.5, 0.75])
        [["count", "25%", "50%", "75%"]]
        .sort_values("50%")
    )
    summary.to_csv(RESULTS_DIR / "rq1_abs_yoy_by_concept.csv")

    y = np.arange(len(summary))
    fig, ax = plt.subplots(figsize=(11, 8))

    ax.hlines(y, summary["25%"], summary["75%"],
              linewidth=6, label="Interquartile range")
    ax.scatter(summary["50%"], y, s=55, zorder=3,
               label="Median")

    ax.set_yticks(y, [
        f"{name} (n={int(n):,})"
        for name, n in zip(summary.index, summary["count"])
    ])
    ax.set_xlabel("Absolute year-over-year change (%)")
    ax.set_title("RQ1: Financial volatility by measure")
    ax.legend()

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig06_rq1_yoy_by_concept.png",
                dpi=160, bbox_inches="tight")
    plt.close(fig)

    print(summary[["count", "50%"]].round(1).to_string())
    print("Figure 6 saved successfully")


def figure7_rq2(yoy):
    print("\nGenerating Figure 7: Unusual changes")

    rate = (
        yoy.groupby("concept")["yoy_outlier"]
        .mean().mul(100).sort_values()
    )
    rate.to_csv(RESULTS_DIR / "rq2_flag_rate_by_concept.csv")

    overall = 100 * yoy["yoy_outlier"].mean()

    plot_data = yoy.copy()
    plot_data["flag"] = np.where(
        plot_data["yoy_outlier"], "Flagged", "Not flagged"
    )
    plot_data["log_abs_prior"] = np.log10(
        plot_data["prior_value"].abs().clip(lower=1)
    )

    fig, axes = plt.subplots(1, 2, figsize=(15, 6))

    axes[0].barh(rate.index, rate.values)
    axes[0].axvline(overall, linestyle="--",
                    label=f"Overall: {overall:.1f}%")
    axes[0].set_xlabel("Percentage flagged")
    axes[0].set_title("Outlier flags by financial measure")
    axes[0].legend()

    sns.histplot(
        data=plot_data,
        x="log_abs_prior",
        hue="flag",
        stat="density",
        common_norm=False,
        bins=60,
        element="step",
        ax=axes[1]
    )
    axes[1].set_xlabel("Prior-year absolute value (log10 USD)")
    axes[1].set_title("Effect of small prior-year values")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig07_rq2_outlier_flags.png",
                dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Save examples for manual SEC filing verification.
    examples = (
        yoy[
            yoy["yoy_outlier"]
            & (yoy["prior_value"].abs() >= 100_000_000)
            & yoy["concept"].isin(["Assets", "Revenue", "NetIncome"])
        ]
        .sort_values("abs_yoy", ascending=False)
        .drop_duplicates("cik")
        .head(10)
    )

    examples[
        ["cik", "adsh", "name", "sic_division", "concept",
         "ddate", "prior_value", "value", "yoy_change"]
    ].to_csv(RESULTS_DIR / "rq2_example_flags.csv", index=False)

    flagged = int(yoy["yoy_outlier"].sum())
    print(f"Overall flag rate: {overall:.1f}%")
    print(f"Flagged observations: {flagged:,} of {len(yoy):,}")
    print("Figure 7 saved successfully")


def figure8_rq3(yoy):
    print("\nGenerating Figure 8: Industry comparisons")

    data = yoy[
        yoy["sic_division"].notna()
        & (yoy["sic_division"] != "Unknown")
    ]

    grouped = (
        data.groupby(["sic_division", "concept"])
        .agg(
            n=("yoy_outlier", "size"),
            rate=("yoy_outlier", "mean")
        )
        .reset_index()
    )
    grouped["rate"] *= 100

    grouped.to_csv(
        RESULTS_DIR / "rq3_flag_rate_by_industry_concept.csv",
        index=False
    )

    overall = (
        data.groupby("sic_division")["yoy_outlier"]
        .agg(n="size", flag_rate="mean")
    )
    overall["flag_rate"] *= 100
    overall = overall.sort_values("flag_rate", ascending=False)

    overall.to_csv(
        RESULTS_DIR / "rq3_flag_rate_by_industry.csv"
    )

    matrix = grouped.pivot(
        index="sic_division", columns="concept", values="rate"
    )
    counts = grouped.pivot(
        index="sic_division", columns="concept", values="n"
    )

    # Hide industry/concept combinations with fewer than 30 records.
    matrix = matrix.where(counts >= 30)
    matrix = matrix.loc[overall.index]
    matrix.index = [
        f"{industry} ({overall.loc[industry, 'flag_rate']:.1f}%)"
        for industry in overall.index
    ]

    fig, ax = plt.subplots(figsize=(15, 7))

    sns.heatmap(
        matrix,
        annot=True,
        fmt=".0f",
        cmap="RdBu_r",
        center=100 * yoy["yoy_outlier"].mean(),
        ax=ax,
        cbar_kws={"label": "YoY changes flagged (%)"}
    )

    ax.set_title("RQ3: Unusual financial changes by industry")
    ax.set_xlabel("Financial measure")
    ax.set_ylabel("Industry (overall flag rate)")
    plt.xticks(rotation=45, ha="right")
    fig.tight_layout()

    fig.savefig(
        FIG_DIR / "fig08_rq3_flag_rate_by_industry.png",
        dpi=160, bbox_inches="tight"
    )
    plt.close(fig)

    print(overall.round(1).to_string())
    print("Figure 8 saved successfully")


def main():
    print("===== SEC PHASE 2 ANALYTICS =====")
    df = pl.read_parquet(DATA_PATH)
    print(f"Loaded {df.height:,} rows and {df.width} columns")

    figure1_filings(df)
    figure2_coverage(df)
    figure3_assets(df)
    wide = build_wide_data(df)
    figure4_relationship(wide)
    figure5_margins(wide)

    yoy = prepare_yoy(df)
    figure6_rq1(yoy)
    figure7_rq2(yoy)
    figure8_rq3(yoy)

    print("\nAll eight figures completed!")


if __name__ == "__main__":
    main()
