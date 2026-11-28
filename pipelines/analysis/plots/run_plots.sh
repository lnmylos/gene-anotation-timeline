#!/usr/bin/env bash
# Rebuild all charts and hero frames from data/analysis and data/qa_kpi.
# Usage (from the repo root): bash pipelines/analysis/plots/run_plots.sh
set -euo pipefail
cd "$(dirname "$0")"

for script in *_chart.py hero_frames/generate_hero_frames.py; do
    echo "Running $script"
    python "$script"
done

echo "All plots rebuilt in docs/assets/"
