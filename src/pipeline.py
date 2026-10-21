"""
EAS 587 Phase 2 - pipeline entry point
Run from repo root:  python src/pipeline.py
Steps: acquire raw -> ingest to parquet -> profile -> clean -> processed
"""
import resource
import sys
import time
from pathlib import Path

import requests

from data_access import download_to_raw
from data_cleaning import ingest_month, profile_all, clean_num
from analytics import main as run_analytics


ROOT=Path(__file__).resolve().parent.parent
RAW_DIR=ROOT/"data"/"raw"
INTERIM_DIR=ROOT/"data"/"interim"
RESULTS_DIR=ROOT/"results"
PROCESSED_DIR=ROOT/"data"/"processed"



MONTHS=["2024q4","2025q1","2025q2","2025q3",
        "2025_10","2025_11","2025_12",
        "2026_01","2026_02","2026_03","2026_04","2026_05","2026_06",
        "2026_07","2026_08","2026_09"]
SEED=42  


def acquire():
    RAW_DIR.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    paths=[]

    for i,month in enumerate(MONTHS):
        filename=f"{month}_notes.zip"
        try:
            paths.append(download_to_raw(filename,RAW_DIR))
        except requests.exceptions.RequestException as e:
            print(f"Failed to download {filename}: {e}")
            raise
        if i<len(MONTHS)-1:
            time.sleep(1) 

    elapsed=time.perf_counter()-start
    print(f"Acquire step done in {elapsed:.1f}s")
    return paths


def ingest(zip_paths):
    start=time.perf_counter()
    for p in zip_paths:
        print(f"Ingesting {p.name}")
        ingest_month(p,INTERIM_DIR)
    print(f"Ingest step done in {time.perf_counter()-start:.1f}s")


def main():
    if "--analytics-only" in sys.argv:
        print("Running analytics using existing processed data")
        run_analytics()
        return

    print("=== Step 1: Acquire raw SEC packages ===")
    zip_paths=acquire()

    print("\n=== Step 2: Ingest NUM/SUB to parquet (chunked) ===")
    ingest(zip_paths)
    print("\n=== Step 3: Profile (polars lazy) ===")
    start=time.perf_counter()
    profile_all(INTERIM_DIR,RESULTS_DIR)
    print(f"Profile step done in {time.perf_counter()-start:.1f}s")
    
    print("\n=== Step 4: Clean NUM -> processed ===")
    start=time.perf_counter()
    clean_num(INTERIM_DIR,PROCESSED_DIR,RESULTS_DIR)
    print(f"Clean step done in {time.perf_counter()-start:.1f}s")

    print("\n=== Step 5: EDA and analytics ===")
    start = time.perf_counter()
    run_analytics()
    print(f"Analytics step done in {time.perf_counter()-start:.1f}s")

    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_mb = peak / (1024 ** 2) if sys.platform == "darwin" else peak / 1024
    print(f"\nPeak memory used: {peak_mb:.0f} MB")


if __name__=="__main__":
    main()