"""
Cumulative genes published, by gene type
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chart_style import INK, LAYOUT

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/analysis/published_genes_yr_by_type.csv"
OUTPUT_PATH = BASE_DIR / "docs/assets/charts/gene_type_counts.png"

COLOR_MAIN = INK
FILL_COLOR = "rgba(31, 41, 55, 0.10)"
N_COLS = 4

PANELS = [
    "protein-coding",
    "pseudo",
    "tRNA",
    "rRNA",
    "ncRNA",
    "snRNA",
    "snoRNA",
    "scRNA",
]


def yearly_series(dff, gene_type, year_min, year_max):
    """Cumulative genes per year for gene_type, reindexed onto a shared
    complete year range (same for every panel) and forward-filled; 0 before
    the type's first recorded year."""
    s = dff[dff["type_of_gene"] == gene_type].set_index("year")["cumulative_genes"]
    return s.reindex(range(year_min, year_max + 1)).ffill().fillna(0)


def make_fig():
    df = pd.read_csv(DATA_PATH)
    dff = df[df["tax_id"] == 9606]
    panels_df = dff[dff["type_of_gene"].isin(PANELS)]
    year_min = panels_df["year"].min()
    year_max = panels_df["year"].max()

    n_rows = -(-len(PANELS) // N_COLS)

    fig = make_subplots(
        rows=n_rows,
        cols=N_COLS,
        subplot_titles=PANELS,
        vertical_spacing=0.16,
        horizontal_spacing=0.05,
    )

    for i, gene_type in enumerate(PANELS):
        row, col = i // N_COLS + 1, i % N_COLS + 1
        series = yearly_series(dff, gene_type, year_min, year_max)

        fig.add_trace(
            go.Scatter(
                x=series.index,
                y=series.values,
                mode="lines",
                line=dict(color=COLOR_MAIN, width=2),
                fill="tozeroy",
                fillcolor=FILL_COLOR,
                showlegend=False,
                hovertemplate="%{x}: %{y}<extra></extra>",
            ),
            row=row,
            col=col,
        )
        fig.update_xaxes(range=[year_min, year_max], row=row, col=col)

    fig.update_layout(
        paper_bgcolor=LAYOUT["paper_bgcolor"],
        plot_bgcolor=LAYOUT["plot_bgcolor"],
        font=LAYOUT["font"],
        width=1400,
        height=280 * n_rows,
        title=dict(
            text="Cumulative genes published, by gene type",
            font=dict(family="Federo, Georgia, serif", size=16, color="#1F2937"),
            x=0.0,
            xanchor="left",
        ),
    )
    fig.update_xaxes(
        gridcolor="#F3F4F6",
        linecolor="#E5E7EB",
        tickfont=dict(size=10, color="#9CA3AF"),
    )
    fig.update_yaxes(
        gridcolor="#F3F4F6",
        linecolor="#E5E7EB",
        tickfont=dict(size=10, color="#9CA3AF"),
    )
    fig.update_annotations(
        font=dict(family="Federo, Georgia, serif", size=12, color="#1F2937")
    )

    return fig


def main():
    fig = make_fig()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(OUTPUT_PATH)
    print(f"wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
