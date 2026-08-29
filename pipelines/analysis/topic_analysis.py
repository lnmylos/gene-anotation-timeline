"""
Cluster publication titles into topics using sentence embeddings.

Pipeline:
  1. Load + clean titles, assign period
  2. (Optional) stratified sample per period to keep runtime sane on CPU/MPS
  3. Encode titles with a biomedical sentence-transformer (cached to disk)
  4. Reduce dimensionality with UMAP
  5. Cluster with HDBSCAN
  6. Name each cluster using TF-IDF top words
  7. Save: title-level cluster assignments + cluster-by-period proportions

Outputs:
  data/processed/title_embeddings.npy (cached, reused across tuning runs)
  data/processed/titles_with_clusters.csv
  data/processed/cluster_names.csv
  data/processed/cluster_by_period.csv
"""

import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer
import umap
import hdbscan
from sklearn.feature_extraction.text import TfidfVectorizer

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parents[2] if "__file__" in dir() else Path(".")
PROCESSED = BASE_DIR / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)
ANALYSIS = BASE_DIR / "data" / "analysis"
ANALYSIS.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "GanjinZero/coder_all"

# Set to None to use the full dataset. Set to an int (e.g. 80000) to use a
# stratified sample per period instead — much faster on CPU/MPS, and a
# perfectly defensible methodological choice to mention in the post.
SAMPLE_TOTAL = 80_000  # <- change to None for full ~890k run
RANDOM_STATE = 42
MIN_TITLE_WORDS = 3

# UMAP_N_NEIGHBORS = 15
# UMAP_N_COMPONENTS = 5
# HDBSCAN_MIN_CLUSTER_FRACTION = 1 / 200  # min_cluster_size scales with corpus size
# HDBSCAN_MIN_CLUSTER_FLOOR = 50

PERIOD_ORDER = [
    "1970s",
    "1980s",
    "1990s",
    "2000-2004",
    "2005-2009",
    "2010-2014",
    "2015-2019",
    "2020-2024",
]


def assign_period(year: int) -> str | None:
    if 1970 <= year <= 1979:
        return "1970s"
    if 1980 <= year <= 1989:
        return "1980s"
    if 1990 <= year <= 1999:
        return "1990s"
    if 2000 <= year <= 2004:
        return "2000-2004"
    if 2005 <= year <= 2009:
        return "2005-2009"
    if 2010 <= year <= 2014:
        return "2010-2014"
    if 2015 <= year <= 2019:
        return "2015-2019"
    if 2020 <= year <= 2024:
        return "2020-2024"
    return None


def get_device() -> str:
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


# ---------------------------------------------------------------------------
# 1. Load + clean
# ---------------------------------------------------------------------------
print("1. Load and clean")

meta = pd.read_csv(
    PROCESSED / "gene2pubmed_metadata.csv",
    usecols=["pubmed_id", "pubdate", "title"],
    dtype={"pubmed_id": str},
)

meta = meta.dropna(subset=["title", "pubdate"])

meta["year"] = meta["pubdate"].str[:4]
meta = meta[meta["year"].str.match(r"^\d{4}$")]
meta["year"] = meta["year"].astype(int)

meta["period"] = meta["year"].apply(assign_period)
meta = meta.dropna(subset=["period"])

meta["title_wordcount"] = meta["title"].str.split().str.len()
before = len(meta)
meta = meta[meta["title_wordcount"] >= MIN_TITLE_WORDS]

print(f"Dropped {before - len(meta):,} titles under {MIN_TITLE_WORDS} words")
print(
    f"{len(meta):,} papers with usable titles across {meta['period'].nunique()} periods"
)

# ---------------------------------------------------------------------------
# 2. Stratified sample (optional)
# ---------------------------------------------------------------------------
print("---------------------------------------------------------------------------")
print("2. Stratified sample")

if SAMPLE_TOTAL is not None:
    n_periods = meta["period"].nunique()
    per_period = max(1, SAMPLE_TOTAL // n_periods)
    meta = (
        meta.groupby("period", group_keys=False)
        .apply(lambda g: g.sample(n=min(len(g), per_period), random_state=RANDOM_STATE))
        .reset_index(drop=True)
    )

    print(
        f"Stratified sample -> {len(meta):,} titles ({per_period:,} target per period)"
    )

meta = meta.reset_index(drop=True)

# ---------------------------------------------------------------------------
# 3. Encode titles (cached)
# ---------------------------------------------------------------------------
print("---------------------------------------------------------------------------")
print("Titles encoding")

device = get_device()
print(f"Using device: {device}")

embeddings_path = PROCESSED / "title_embeddings.npy"
ids_path = PROCESSED / "title_embeddings_ids.npy"

model = SentenceTransformer(MODEL_NAME, device=device)

# Quick timing sanity check on a small batch first
# test_titles = (
#    meta["title"].sample(min(2000, len(meta)), random_state=RANDOM_STATE).tolist()
# )
# start = time.time()
# _ = model.encode(test_titles, batch_size=64, device=device, show_progress_bar=False)
# elapsed = time.time() - start
# est_total_min = (len(meta) / len(test_titles)) * elapsed / 60
# print(
#    f"Timing check: {elapsed:.1f}s for {len(test_titles):,} titles"
#    f"-> est. {est_total_min:.1f} min for full set of {len(meta):,}"
# )

if embeddings_path.exists() and ids_path.exists():
    cached_ids = np.load(ids_path, allow_pickle=True)
    if len(cached_ids) == len(meta) and (cached_ids == meta["pubmed_id"].values).all():
        print(" Found matching cached embeddings, loading ....")
        embeddings = np.load(embeddings_path)
    else:
        embeddings = None
else:
    embeddings = None

if embeddings is None:
    print(f"Encoding {len(meta):,} titles ... (this is the slow step)")
    embeddings = model.encode(
        meta["title"].tolist(),
        batch_size=64,
        device=device,
        show_progress_bar=True,
    )
    np.save(embeddings_path, embeddings)
    np.save(ids_path, meta["pubmed_id"].values)

    print(f"Cached embeddings -> {embeddings_path}")

# ---------------------------------------------------------------------------
# 4. UMAP dimensionality reduction
# ---------------------------------------------------------------------------
print("---------------------------------------------------------------------------")
print("Running UMAP ...")
# reducer = umap.UMAP(
#    n_neighbors=UMAP_N_NEIGHBORS,
#    n_components=UMAP_N_COMPONENTS,
#    metric="cosine",
#    random_state=RANDOM_STATE,
# )
reducer = umap.UMAP(n_neighbors=10, n_components=10, metric="cosine", random_state=42)
reduced = reducer.fit_transform(embeddings)

# ---------------------------------------------------------------------------
# 5. HDBSCAN clustering
# ---------------------------------------------------------------------------
print("---------------------------------------------------------------------------")
print("Clustering ...")

min_cluster_size = max(
    HDBSCAN_MIN_CLUSTER_FLOOR, int(len(meta) * HDBSCAN_MIN_CLUSTER_FRACTION)
)
print("---------------------------------------------------------------------------")
print(f"Running HDBSCAN (min_cluster_size={min_cluster_size}) ...")
# clusterer = hdbscan.HDBSCAN(min_cluster_size=min_cluster_size, metric="euclidean")
clusterer = hdbscan.HDBSCAN(
    min_cluster_size=100,
    min_samples=5,
    cluster_selection_method="leaf",  # leaf instead of eom -> more smaller clusters
    metric="euclidean",
)
meta["topic_cluster"] = clusterer.fit_predict(reduced)

counts = meta["topic_cluster"].value_counts().sort_index()
n_noise = (meta["topic_cluster"] == -1).sum()
print(
    f"{meta['topic_cluster'].nunique() - (1 if -1 in counts.index else 0)} clusters found"
)
print(f"{n_noise:,} titles unclustered ({n_noise / len(meta):.1%})")
print(counts)

# ---------------------------------------------------------------------------
# 6. Name clusters via TF-IDF
# ---------------------------------------------------------------------------
print("---------------------------------------------------------------------------")
print("Naming clusters ...")


def simple_tokenise(text: str) -> str:
    import re

    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    return text


meta["clean_title"] = meta["title"].apply(simple_tokenise)

cluster_ids = sorted(c for c in meta["topic_cluster"].unique() if c != -1)
cluster_docs = {
    c: " ".join(meta.loc[meta.topic_cluster == c, "clean_title"]) for c in cluster_ids
}

vectorizer = TfidfVectorizer(max_features=5000, stop_words="english", min_df=2)
tfidf_matrix = vectorizer.fit_transform(cluster_docs.values())
vocab = vectorizer.get_feature_names_out()

cluster_names = []
for i, c in enumerate(cluster_docs.keys()):
    top_idx = tfidf_matrix[i].toarray().flatten().argsort()[::-1][:8]
    top_words = [vocab[idx] for idx in top_idx]
    cluster_names.append(
        {
            "cluster": c,
            "size": int((meta.topic_cluster == c).sum()),
            "top_words": ", ".join(top_words),
        }
    )
    print(f"Cluster {c} (n={cluster_names[-1]['size']:,}): {', '.join(top_words)}")

cluster_names_df = pd.DataFrame(cluster_names).sort_values("size", ascending=False)
cluster_names_df.to_csv(ANALYSIS / "cluster_names.csv", index=False)

# ---------------------------------------------------------------------------
# 6b. Group fine clusters into broader parent categories
# ---------------------------------------------------------------------------
print("---------------------------------------------------------------------------")
print("Grouping clusters into parent categories ...")

from sklearn.cluster import AgglomerativeClustering

N_PARENT_CLUSTERS = 20  # tried 8, 10, 12

centroids = np.array(
    [embeddings[meta.topic_cluster == c].mean(axis=0) for c in cluster_ids]
)

agg = AgglomerativeClustering(
    n_clusters=N_PARENT_CLUSTERS, metric="cosine", linkage="average"
)
parent_labels = agg.fit_predict(centroids)

cluster_to_parent = dict(zip(cluster_ids, parent_labels))
meta["parent_cluster"] = meta["topic_cluster"].map(cluster_to_parent)
# noise points (-1) stay as -1, map() leaves them as NaN — fix that:
meta["parent_cluster"] = meta["parent_cluster"].fillna(-1).astype(int)

# Name parent clusters via TF-IDF, same approach as before
parent_ids = sorted(p for p in meta["parent_cluster"].unique() if p != -1)
parent_docs = {
    p: " ".join(meta.loc[meta.parent_cluster == p, "clean_title"]) for p in parent_ids
}

parent_vectorizer = TfidfVectorizer(max_features=5000, stop_words="english", min_df=2)
parent_tfidf = parent_vectorizer.fit_transform(parent_docs.values())
parent_vocab = parent_vectorizer.get_feature_names_out()

parent_names = []
for i, p in enumerate(parent_docs.keys()):
    top_idx = parent_tfidf[i].toarray().flatten().argsort()[::-1][:10]
    top_words = [parent_vocab[idx] for idx in top_idx]
    parent_names.append(
        {
            "parent_cluster": p,
            "size": int((meta.parent_cluster == p).sum()),
            "top_words": ", ".join(top_words),
            "member_clusters": [c for c, par in cluster_to_parent.items() if par == p],
        }
    )
    print(f"Parent {p} (n={parent_names[-1]['size']:,}): {', '.join(top_words)}")

parent_names_df = pd.DataFrame(parent_names).sort_values("size", ascending=False)
parent_names_df.to_csv(ANALYSIS / "parent_cluster_names.csv", index=False)

# ---------------------------------------------------------------------------
# 7. Save title-level assignments + cluster-by-period proportions
# ---------------------------------------------------------------------------
print("---------------------------------------------------------------------------")
print("saving...")
out_cols = ["pubmed_id", "period", "title", "topic_cluster"]
meta[out_cols].to_csv(PROCESSED / "titles_with_clusters.csv", index=False)

cluster_by_period = (
    meta[meta.topic_cluster != -1]
    .groupby(["period", "parent_cluster"])
    .size()
    .reset_index(name="count")
)
cluster_by_period["period"] = pd.Categorical(
    cluster_by_period["period"], categories=PERIOD_ORDER, ordered=True
)
cluster_by_period = cluster_by_period.sort_values(["period", "parent_cluster"])
cluster_by_period["pct"] = cluster_by_period.groupby("period")["count"].transform(
    lambda x: x / x.sum()
)
cluster_by_period.to_csv(ANALYSIS / "cluster_by_period.csv", index=False)
print("Done")
