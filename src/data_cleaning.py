"""
Cleaning and transformation
"""
import time
import zipfile
from pathlib import Path

import pandas as pd
import polars as pl
import pyarrow as pa
import pyarrow.parquet as pq

CHUNK_ROWS=500_000


def tsv_to_parquet(z,member,out_path,month):

    tmp_path=out_path.with_suffix(".part")
    writer=None
    n_rows=0
    with pd.read_csv(
        z.open(member),
        sep="\t",
        dtype=str,                 
        keep_default_na=False,     
        na_values=[""],
        chunksize=CHUNK_ROWS,
        encoding_errors="replace",
    ) as reader:
        try:
            for chunk in reader:
                chunk["source_month"]=month
                table=pa.Table.from_pandas(chunk,preserve_index=False)
                if writer is None:
                    writer=pq.ParquetWriter(tmp_path,table.schema)
                else:
                    table=table.cast(writer.schema) 
                writer.write_table(table)
                n_rows+=len(chunk)
        finally:
            if writer is not None:
                writer.close()
    tmp_path.rename(out_path)
    return n_rows


def ingest_month(zip_path,interim_dir,tables=("num","sub")):
    zip_path=Path(zip_path)
    interim_dir=Path(interim_dir)
    interim_dir.mkdir(parents=True,exist_ok=True)
    month=zip_path.name.replace("_notes.zip","")

    with zipfile.ZipFile(zip_path) as z:
        for t in tables:
            out_path=interim_dir/f"{t}_{month}.parquet"
            if out_path.exists():
                print(f"  {out_path.name} exists, skipping")
                continue
            start=time.perf_counter()
            n=tsv_to_parquet(z,f"{t}.tsv",out_path,month)
            print(f"  {t}_{month}: {n:,} rows in {time.perf_counter()-start:.1f}s")




NUM_KEY=["adsh","tag","version","ddate","qtrs","uom","dimh","iprx","coreg"]


def profile_columns(lf,name,results_dir):
    schema=lf.collect_schema()
    cols=schema.names()
    n_rows=lf.select(pl.len()).collect().item()
    agg=lf.select(
        *[pl.col(c).null_count().alias(f"nulls|{c}") for c in cols],
        *[pl.col(c).approx_n_unique().alias(f"uniq|{c}") for c in cols],
    ).collect()
    prof=pl.DataFrame({
        "column":cols,
        "stored_dtype":[str(schema[c]) for c in cols],
        "approx_unique":[agg[f"uniq|{c}"][0] for c in cols],
        "nulls":[agg[f"nulls|{c}"][0] for c in cols],
    }).with_columns((100*pl.col("nulls")/n_rows).round(2).alias("null_pct")).sort("null_pct",descending=True)
    prof.write_csv(results_dir/f"profile_{name}_columns.csv")
    print(f"\n{name.upper()}: {n_rows:,} rows, {len(cols)} columns")
    print(prof)
    return n_rows


def missing_by_month(lf,name,results_dir):
    cols=[c for c in lf.collect_schema().names() if c!="source_month"]
    out=(lf.group_by("source_month")
         .agg(pl.len().alias("rows"),*[(100*pl.col(c).null_count()/pl.len()).round(2).alias(c) for c in cols])
         .sort("source_month")
         .collect())
    out.write_csv(results_dir/f"missing_by_month_{name}.csv")


def top_values(lf,col,name,results_dir,k=20):
    out=(lf.group_by(col).agg(pl.len().alias("count"))
         .sort("count",descending=True).head(k).collect())
    out.write_csv(results_dir/f"top_{name}_{col}.csv")
    print(f"\nTop {col} in {name.upper()}:")
    print(out)
def count_num_duplicates(interim_dir,results_dir):
    rows=[]
    for f in sorted(interim_dir.glob("num_*.parquet")):
        lf=pl.scan_parquet(f)
        total=lf.select(pl.len()).collect().item()
        d=(lf.select(pl.struct(NUM_KEY).hash().alias("h"))
             .group_by("h").agg(pl.len().alias("n"))
             .filter(pl.col("n")>1)
             .select(pl.len().alias("dup_groups"),(pl.col("n")-1).sum().alias("extra_rows"))
             .collect())
        rows.append({"file":f.name,"rows":total,"dup_groups":d["dup_groups"][0],"extra_rows":d["extra_rows"][0]})
    out=pl.DataFrame(rows)
    out.write_csv(results_dir/"num_duplicates.csv")
    print("\nNUM duplicates on SEC key:")
    print(out)

def profile_num_by_month(num_files,results_dir):
    
    rows=[]
    for f in num_files:
        lf=pl.scan_parquet(f)
        schema=lf.collect_schema()
        n=lf.select(pl.len()).collect().item()
        for c in schema.names():
            s=lf.select(pl.col(c).null_count().alias("nulls"),
                        pl.col(c).approx_n_unique().alias("uniq")).collect()
            rows.append({"month":f.stem.replace("num_",""),"column":c,"stored_dtype":str(schema[c]),
                         "rows":n,"approx_unique":s["uniq"][0],"nulls":s["nulls"][0]})
    by_month=pl.DataFrame(rows).with_columns((100*pl.col("nulls")/pl.col("rows")).round(2).alias("null_pct"))
    by_month.write_csv(results_dir/"profile_num_by_month.csv")

    
    overall=(by_month.group_by("column","stored_dtype")
             .agg(pl.col("rows").sum(),pl.col("nulls").sum(),
                  pl.col("approx_unique").max().alias("max_file_approx_unique"))
             .with_columns((100*pl.col("nulls")/pl.col("rows")).round(2).alias("null_pct"))
             .sort("null_pct",descending=True))
    overall.write_csv(results_dir/"profile_num_columns.csv")
    print(f"\nNUM: {overall['rows'][0]:,} rows across {len(num_files)} files")
    print(overall)

def top_values_by_file(files,col,name,results_dir,k=20):
    parts=[pl.scan_parquet(f).group_by(col).agg(pl.len().alias("count")).collect() for f in files]
    out=(pl.concat(parts).group_by(col).agg(pl.col("count").sum())
         .sort("count",descending=True).head(k))
    out.write_csv(results_dir/f"top_{name}_{col}.csv")
    print(f"\nTop {col} in {name.upper()}:")
    print(out)

def profile_all(interim_dir,results_dir):
    interim_dir=Path(interim_dir)
    results_dir=Path(results_dir)
    results_dir.mkdir(parents=True,exist_ok=True)

    num_files=sorted(interim_dir.glob("num_*.parquet"))
    sub=pl.scan_parquet(str(interim_dir/"sub_*.parquet"))  

    profile_num_by_month(num_files,results_dir)
    profile_columns(sub,"sub",results_dir)
    missing_by_month(sub,"sub",results_dir)

    for col in ["uom","tag","dimn","iprx"]:
        top_values_by_file(num_files,col,"num",results_dir)
    for col in ["form","sic","source_month"]:
        top_values(sub,col,"sub",results_dir)

    count_num_duplicates(interim_dir,results_dir)

   
    n_sub=sub.select(pl.len()).collect().item()
    n_adsh=sub.select(pl.col("adsh").n_unique()).collect().item()
    print(f"\nSUB rows: {n_sub:,}  unique adsh: {n_adsh:,}  -> {'OK' if n_sub==n_adsh else 'NOT UNIQUE'}")           



BS_TAGS=["Assets","Liabilities","StockholdersEquity",
         "AssetsCurrent","LiabilitiesCurrent","CashAndCashEquivalentsAtCarryingValue",
         "LongTermDebtNoncurrent","RetainedEarningsAccumulatedDeficit"]
FLOW_TAGS=["Revenues","RevenueFromContractWithCustomerExcludingAssessedTax",
           "NetIncomeLoss","NetCashProvidedByUsedInOperatingActivities",
           "OperatingIncomeLoss","GrossProfit","CostOfRevenue",
           "ResearchAndDevelopmentExpense","InterestExpense","IncomeTaxExpenseBenefit",
           "NetCashProvidedByUsedInInvestingActivities","NetCashProvidedByUsedInFinancingActivities"]

CONCEPTS={
    "Assets":("Assets",1),
    "Liabilities":("Liabilities",1),
    "StockholdersEquity":("Equity",1),
    "AssetsCurrent":("CurrentAssets",1),
    "LiabilitiesCurrent":("CurrentLiabilities",1),
    "CashAndCashEquivalentsAtCarryingValue":("Cash",1),
    "LongTermDebtNoncurrent":("LongTermDebt",1),
    "RetainedEarningsAccumulatedDeficit":("RetainedEarnings",1),
    "Revenues":("Revenue",1),
    "RevenueFromContractWithCustomerExcludingAssessedTax":("Revenue",2),
    "NetIncomeLoss":("NetIncome",1),
    "NetCashProvidedByUsedInOperatingActivities":("OperatingCashFlow",1),
    "OperatingIncomeLoss":("OperatingIncome",1),
    "GrossProfit":("GrossProfit",1),
    "CostOfRevenue":("CostOfRevenue",1),
    "ResearchAndDevelopmentExpense":("RnD",1),
    "InterestExpense":("InterestExpense",1),
    "IncomeTaxExpenseBenefit":("IncomeTax",1),
    "NetCashProvidedByUsedInInvestingActivities":("InvestingCashFlow",1),
    "NetCashProvidedByUsedInFinancingActivities":("FinancingCashFlow",1),
}
FORMS=["10-K","10-K/A","10-Q","10-Q/A"]

KEEP_COLS=["adsh","cik","name","sic","sic_division","form","fy","fp","filed","source_month",
           "tag","concept","ddate","period_year","qtrs","value","signed_log10_value",
           "prior_value","yoy_change","yoy_outlier"]


def sic_division(col):
    
    s=col.cast(pl.Int32,strict=False)
    return (pl.when(s.is_null()).then(pl.lit("Unknown"))
            .when(s<1000).then(pl.lit("Agriculture"))
            .when(s<1500).then(pl.lit("Mining"))
            .when(s<1800).then(pl.lit("Construction"))
            .when(s<4000).then(pl.lit("Manufacturing"))
            .when(s<5000).then(pl.lit("Transport & Utilities"))
            .when(s<5200).then(pl.lit("Wholesale"))
            .when(s<6000).then(pl.lit("Retail"))
            .when(s<6800).then(pl.lit("Finance & Real Estate"))
            .when(s<9000).then(pl.lit("Services"))
            .when(s<9900).then(pl.lit("Public Admin"))
            .otherwise(pl.lit("Nonclassifiable")))


def clean_num(interim_dir,processed_dir,results_dir):
    interim_dir=Path(interim_dir)
    processed_dir=Path(processed_dir)
    results_dir=Path(results_dir)
    processed_dir.mkdir(parents=True,exist_ok=True)

    steps=[]
    def log(label,lf):
        n=lf.select(pl.len()).collect().item()
        steps.append({"step":label,"rows":n})
        print(f"  {label}: {n:,}")

    num=pl.scan_parquet(str(interim_dir/"num_*.parquet"))
    sub=(pl.scan_parquet(str(interim_dir/"sub_*.parquet"))
         .select("adsh","cik","name","sic","form","fy","fp","filed"))
    log("raw NUM",num)

    
    lf=num.filter(pl.col("uom")=="USD")
    log("USD only",lf)
    lf=lf.filter((pl.col("dimn")=="0")&(pl.col("iprx")=="0")&pl.col("coreg").is_null())
    log("company-level primary values",lf)
    lf=lf.filter(pl.col("tag").is_in(list(CONCEPTS)))
    log("core tags",lf)
    lf=lf.filter(
        (pl.col("tag").is_in(BS_TAGS)&(pl.col("qtrs")=="0"))|
        (pl.col("tag").is_in(FLOW_TAGS)&(pl.col("qtrs")=="4")))
    log("comparable periods (balance sheet qtrs=0, flows qtrs=4)",lf)

    
    lf=lf.join(sub,on="adsh",how="inner").filter(pl.col("form").str.strip_chars().is_in(FORMS))
    log("10-K / 10-Q filings",lf)

    
    lf=lf.with_columns(
        pl.col("value").cast(pl.Float64,strict=False).alias("value_num"),
        pl.col("ddate").str.strptime(pl.Date,"%Y%m%d",strict=False),
        pl.col("filed").str.strptime(pl.Date,"%Y%m%d",strict=False),
        pl.col("qtrs").cast(pl.Int8),
        pl.col("cik").cast(pl.Int64),
        pl.col("fy").cast(pl.Int16,strict=False),
        pl.col("name").str.strip_chars().str.to_uppercase(),
        pl.col("form").str.strip_chars(),
    )
    parse_fail=(lf.filter(pl.col("value").is_not_null()&pl.col("value_num").is_null())
                  .select(pl.len()).collect().item())
    print(f"  value parse failures: {parse_fail:,}")
    lf=lf.filter(pl.col("value_num").is_not_null()).drop("value").rename({"value_num":"value"})
    log("non-null numeric value",lf)

    
    lf=lf.with_columns(
        pl.col("tag").replace_strict({k:v[0] for k,v in CONCEPTS.items()}).alias("concept"),
        pl.col("tag").replace_strict({k:v[1] for k,v in CONCEPTS.items()},return_dtype=pl.Int8).alias("tag_priority"),
    )

    
    
    lf=(lf.sort(["filed","tag_priority"],descending=[True,False])
          .unique(subset=["cik","concept","ddate","qtrs"],keep="first",maintain_order=True))
    log("deduplicated on (cik, concept, ddate, qtrs)",lf)

    
    lf=lf.filter(~(pl.col("concept").is_in(["Assets","Liabilities"])&(pl.col("value")<0)))
    log("dropped negative assets/liabilities",lf)

    
    lf=lf.with_columns(
        sic_division(pl.col("sic")).alias("sic_division"),
        pl.col("ddate").dt.year().alias("period_year"),
        (pl.col("value").sign()*(pl.col("value").abs()+1).log10()).alias("signed_log10_value"),
    )

    df=lf.collect()  

    
    prior=df.select("cik","concept","qtrs",
                    pl.col("ddate").alias("prior_ddate"),pl.col("value").alias("prior_value"))
    df=(df.with_columns(pl.col("ddate").dt.offset_by("-1y").alias("prior_ddate"))
          .join(prior,on=["cik","concept","qtrs","prior_ddate"],how="left")
          .with_columns(
              pl.when(pl.col("prior_value").abs()>0)
                .then((pl.col("value")-pl.col("prior_value"))/pl.col("prior_value").abs())
                .alias("yoy_change")))

    
    fences=(df.filter(pl.col("yoy_change").is_not_null())
              .group_by("concept")
              .agg(pl.col("yoy_change").quantile(0.25).alias("q1"),
                   pl.col("yoy_change").quantile(0.75).alias("q3")))
    df=(df.join(fences,on="concept",how="left")
          .with_columns(
              ((pl.col("yoy_change")<pl.col("q1")-3*(pl.col("q3")-pl.col("q1")))|
               (pl.col("yoy_change")>pl.col("q3")+3*(pl.col("q3")-pl.col("q1"))))
              .fill_null(False).alias("yoy_outlier"))
          .select(KEEP_COLS))
    print(f"  YoY far-out outliers flagged (kept): {df['yoy_outlier'].sum():,}")
    print(f"  rows with a YoY value: {df['yoy_change'].is_not_null().sum():,}")

    out=processed_dir/"sec_financials_clean.parquet"
    df.write_parquet(out)
    steps.append({"step":"final processed","rows":df.height})
    pl.DataFrame(steps).write_csv(results_dir/"cleaning_steps.csv")
    print(f"  saved {out.name}: {df.height:,} rows, {df.width} columns")
    print(df.schema)
    return df.height    