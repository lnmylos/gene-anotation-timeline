"""
Extract top words from publication titles by time period.
Two approaches:
  1. Raw frequency, most common words per period
  2. TF-IDF, most distinctive words per period

Time bins:
  - Decades: 1970s, 1980s, 1990s
  - 5-year bins: 2000-2004, 2005-2009, 2010-2014, 2015-2019, 2020-2024

Outputs:
  data/analysis/top_words_by_period.csv
  data/analysis/tfidf_by_period.csv
"""

import re
import pandas as pd
from pathlib import Path
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer

BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED = BASE_DIR / "data" / "processed"
ANALYSIS = BASE_DIR / "data" / "analysis"

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
TOP_N = 20

STOPWORDS = {
    # English
    "the",
    "a",
    "an",
    "and",
    "or",
    "of",
    "in",
    "to",
    "for",
    "with",
    "by",
    "from",
    "on",
    "at",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "its",
    "it",
    "this",
    "that",
    "as",
    "not",
    "no",
    "but",
    "via",
    "into",
    "than",
    "their",
    "also",
    "two",
    "three",
    "de",
    "la",
    "et",
    # Domain — too generic
    "gene",
    "genes",
    "human",
    "protein",
    "proteins",
    "cell",
    "cells",
    "expression",
    "receptor",
    "factor",
    "analysis",
    "study",
    "role",
    "effect",
    "effects",
    "using",
    "based",
    "associated",
    "case",
    "patients",
    "novel",
    "new",
    "type",
    "sequence",
    "sequences",
    "binding",
    "activity",
    "functional",
    "function",
    "identification",
    "characterization",
    "structure",
    "number",
    "high",
    "low",
    "different",
    "specific",
    "single",
    "multiple",
    "molecular",
    "shows",
    "show",
    "results",
    "result",
    "large",
    "small",
    "coli",
    "escherichia",
    "acid",
    "yeast",
    "cerevisiae",
    "saccharomyces",
    "saccharomyce",
    "alpha",
    "beta",
    "association",
    "promotes",
    "between",
    "through",
    "dependent",
    "induced",
    "mediated",
    "studies",
    "properties",
    "region",
    "family",
    "domain",
    "activation",
    "regulation",
    "growth",
    "risk",
    "analysi",
    "propertie",
    "studie",
    "analyse",
    "patient",
    "non",
    "levels",
    "level",
    "like",
    "inhibits",
    "targeting",
    "related",
    "structural",
    "primary",
    "chinese",
    "regulates",
    "regulating",
    "response",
}


# ---------------------------------------------------------------------------
# Time bin assignment
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
print("Loading metadata …")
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

print(f"  {len(meta):,} papers with titles across {meta['period'].nunique()} periods")


# ---------------------------------------------------------------------------
# Tokenise
# ---------------------------------------------------------------------------
MERGE = {
    "polymorphisms": "polymorphism",
    "mutations": "mutation",
    "patients": "patient",
    "studies": "study",
    "analyses": "analysis",
    "properties": "property",
    "kinases": "kinase",
    "variants": "variant",
    "microrna": "mir",
    "micrornas": "mir",
    "lncrna": "lncrna",
}


def tokenise(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    tokens = text.split()
    # naive stemming — merge plurals
    # tokens = [t[:-1] if t.endswith("s") and len(t) > 3 else t for t in tokens]
    tokens = [MERGE.get(t, t) for t in tokens]
    return [t for t in tokens if len(t) > 2 and t not in STOPWORDS]


meta["tokens"] = meta["title"].apply(tokenise)

# ---------------------------------------------------------------------------
# 1. Raw frequency
# ---------------------------------------------------------------------------
print("Computing word frequencies …")
freq_records = []

for period in PERIOD_ORDER:
    subset = meta[meta["period"] == period]
    all_tokens = [t for tokens in subset["tokens"] for t in tokens]
    counter = Counter(all_tokens)
    for word, count in counter.most_common(TOP_N):
        freq_records.append(
            {
                "period": period,
                "word": word,
                "count": count,
                "rank": len(freq_records) % TOP_N + 1,
            }
        )

freq_df = pd.DataFrame(freq_records)

# recompute rank cleanly
freq_df["rank"] = (
    freq_df.groupby("period")["count"].rank(ascending=False, method="first").astype(int)
)

out_freq = ANALYSIS / "top_words_by_period.csv"
freq_df.to_csv(out_freq, index=False)
print(f"  Saved → {out_freq}")

# ---------------------------------------------------------------------------
# 2. TF-IDF — one document per period
# ---------------------------------------------------------------------------
print("Computing TF-IDF …")

period_docs = {
    period: " ".join(
        t for tokens in meta[meta["period"] == period]["tokens"] for t in tokens
    )
    for period in PERIOD_ORDER
}

vectorizer = TfidfVectorizer(max_features=5000)
tfidf_matrix = vectorizer.fit_transform(list(period_docs.values()))
vocab = vectorizer.get_feature_names_out()

tfidf_records = []
for i, period in enumerate(PERIOD_ORDER):
    scores = tfidf_matrix[i].toarray().flatten()
    top_idx = scores.argsort()[::-1][:TOP_N]
    for rank, idx in enumerate(top_idx, 1):
        tfidf_records.append(
            {
                "period": period,
                "word": vocab[idx],
                "tfidf": round(float(scores[idx]), 4),
                "rank": rank,
            }
        )

tfidf_df = pd.DataFrame(tfidf_records)

out_tfidf = ANALYSIS / "tfidf_by_period.csv"
tfidf_df.to_csv(out_tfidf, index=False)
print(f"  Saved → {out_tfidf}")

# ---------------------------------------------------------------------------
# In line preview
# ---------------------------------------------------------------------------
print("\n--- Top 5 words by frequency ---")
for period in PERIOD_ORDER:
    words = freq_df[freq_df["period"] == period].nsmallest(20, "rank")["word"].tolist()
    print(f"  {period}: {', '.join(words)}")

print("\n--- Top 5 words by TF-IDF ---")
for period in PERIOD_ORDER:
    words = (
        tfidf_df[tfidf_df["period"] == period].nsmallest(20, "rank")["word"].tolist()
    )
    print(f"  {period}: {', '.join(words)}")
