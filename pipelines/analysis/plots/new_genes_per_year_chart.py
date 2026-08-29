"""
New genes entering the literature each year
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from chart_style import INK, LAYOUT

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/analysis/published_genes_yr_by_type.csv"
OUTPUT_PATH = BASE_DIR / "docs/assets/charts/new_genes_per_year.png"


def make_fig():
    df = pd.read_csv(DATA_PATH)
    dff = df[(df["tax_id"] == 9606) & (df["type_of_gene"] != "biological-region")]

    year_min, year_max = dff["year"].min(), dff["year"].max()
    total = None
    for gtype in dff["type_of_gene"].unique():
        s = dff[dff["type_of_gene"] == gtype].set_index("year")["cumulative_genes"]
        s = s.reindex(range(year_min, year_max + 1)).ffill().fillna(0)
        total = s if total is None else total.add(s, fill_value=0)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=total.index,
            y=total.values,
            name="nb genes",
            marker_color=INK,
            mode="lines+markers",
            showlegend=False,
        )
    )

    fig.update_layout(LAYOUT)
    fig.update_layout(
        width=1400,
        height=520,
        title=dict(
            text="New genes entering the literature each year",
            font=dict(family="Federo, Georgia, serif", size=16, color="#1F2937"),
            x=0.0,
            xanchor="left",
        ),
    )
    fig.update_yaxes(title_text="nb genes")

    return fig


def main():
    fig = make_fig()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(OUTPUT_PATH)
    print(f"wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
