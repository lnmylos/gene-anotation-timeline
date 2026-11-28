#!/usr/bin/env bash
# Rebuild the result tables in data/analysis from data/processed.
# Usage (from the repo root): bash pipelines/analysis/run_analysis.sh
set -euo pipefail
cd "$(dirname "$0")"

steps=(
    nb_publication_yr.py   # must run before nb_genes_yr.py
    nb_genes_yr.py
    publication_spam.py
    gini_by_year.py
    top_genes_by_year.py
    never_published_by_type.py
    titles_analysis.py
    topic_analysis.py
)

for step in "${steps[@]}"; do
    echo "Running $step"
    python "$step"
done

echo "All result tables rebuilt in data/analysis/"
