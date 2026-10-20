import io
import zipfile
from pathlib import Path

import requests

BASE_URL = (
    "https://www.sec.gov/files/dera/data/"
    "financial-statement-notes-data-sets/"
)

HEADERS = {
    "User-Agent": (
        "Joebin Peter Soosairaj and Shreyas Aravind "
        "EAS587 project joebinpe@buffalo.edu"
    )
}


def download_sec_package(filename):
    url = BASE_URL + filename

    print(f"Accessing SEC package: {filename}")

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=120
    )

    response.raise_for_status()

    return zipfile.ZipFile(io.BytesIO(response.content))


def download_to_raw(filename,dest_dir):
    dest_dir=Path(dest_dir)
    dest_dir.mkdir(parents=True,exist_ok=True)
    out_path=dest_dir/filename

    
    if out_path.exists() and out_path.stat().st_size>0:
        print(f"{filename} already downloaded, skipping")
        return out_path

    url=BASE_URL+filename
    print(f"Downloading {filename} ...")

    
    tmp_path=out_path.with_suffix(".part")
    with requests.get(url,headers=HEADERS,timeout=120,stream=True) as response:
        response.raise_for_status()
        with open(tmp_path,"wb") as f:
            for chunk in response.iter_content(chunk_size=1024*1024):  # 1 MB at a time
                f.write(chunk)
    tmp_path.rename(out_path)

    size_mb=out_path.stat().st_size/(1024**2)
    print(f"Saved {out_path.name} ({size_mb:.1f} MB)")
    return out_path


if __name__ == "__main__":
    package = download_sec_package("2026_01_notes.zip")

    print("\nFiles available in the package:")

    for filename in package.namelist():
        print(filename)