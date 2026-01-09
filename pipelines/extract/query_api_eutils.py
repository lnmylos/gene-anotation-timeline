"""
Extraction publication metadata to gene2pubmed.csv using NCBI E-utilities
"""

import os
import time
from pathlib import Path

import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data" / "processed" / "selected_gene2pubmed.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "gene2pubmed_metadata.csv"
BATCH_SIZE = 200
EMAIL = "email@mail.com"
NCBI_EUTILS_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def chunk_list(lst, n):
    """Chunking function for a list"""
    for i in range(0, len(lst), n):
        yield lst[i : i + n]


def fetch_pubmed_metadata(pubmed_ids):
    """
    Fetch pubmed metadata for a batch of pubmed_ids from the eutils API.
    Returns: dict of pubmed_id -> {pubdate, title, source, authors}
    """
    id_str = ",".join(pubmed_ids)
    url = f"{NCBI_EUTILS_BASE}/esummary.fcgi"
    params = {"db": "pubmed", "id": id_str, "retmode": "json", "email": EMAIL}

    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()

    results = {}

    for uid, record in data["result"].items():
        if uid == "uids":
            continue
        pubdate = record.get("pubdate", "")
        title = record.get("title", "")
        source = record.get("source", "")
        authors_list = record.get("authors", [])
        authors = (
            "; ".join([a.get("name", "") for a in authors_list]) if authors_list else ""
        )

        results[uid] = {
            "pubdate": pubdate,
            "title": title,
            "source": source,
            "authors": authors,
        }

    return results


df = pd.read_csv(INPUT_FILE)
pubmed_ids = df["pubmed_id"].astype(str).unique()

if os.path.exists(OUTPUT_FILE):
    output_df = pd.read_csv(OUTPUT_FILE)
    output_dict = {
        str(row["pubmed_id"]): {
            "pubdate": row["pubdate"],
            "title": row["title"],
            "source": row["source"],
            "authors": row["authors"],
        }
        for idx, row in output_df.iterrows()
    }
else:
    output_dict = {}


to_fetch = [pmid for pmid in pubmed_ids if pmid not in output_dict]

for i, batch in enumerate(chunk_list(to_fetch, BATCH_SIZE), 1):

    # fetch the data
    batch_results = fetch_pubmed_metadata(batch)

    # update output
    output_dict.update(batch_results)

    # save the file by batch in case the api give a 500
    if i % 50 == 0 or i == (len(to_fetch) // BATCH_SIZE + 1):
        output_df = pd.DataFrame(
            [{"pubmed_id": k, **v} for k, v in output_dict.items()]
        )
        output_df.to_csv(OUTPUT_FILE, index=False)

    time.sleep(0.4)  # polite delay
