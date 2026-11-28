"""
Cumulative genes published, by gene type
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chart_style import (
    SITE_FONT,
    SITE_GRID,
    SITE_INK,
    SITE_LAYOUT,
    SITE_PURPLE_DEEP,
    gene_type_colors,
)

from chart_style import CHART_WIDTH, FONT_BASE, FONT_PANEL, FONT_TICK, FONT_TITLE

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/analysis/published_genes_yr_by_type.csv"
OUTPUT_PATH1 = BASE_DIR / "docs/assets/charts/gene_type_counts.png"
OUTPUT_PATH2 = BASE_DIR / "docs/assets/charts/gene_type_counts.svg"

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
        x_title="year",
        y_title="nb of genes",
    )

    for i, gene_type in enumerate(PANELS):
        row, col = i // N_COLS + 1, i % N_COLS + 1
        series = yearly_series(dff, gene_type, year_min, year_max)
        line_color, fill_color = gene_type_colors(gene_type)

        fig.add_trace(
            go.Scatter(
                x=series.index,
                y=series.values,
                mode="lines",
                line=dict(color=line_color, width=2),
                fill="tozeroy",
                fillcolor=fill_color,
                showlegend=False,
                hovertemplate="%{x}: %{y}<extra></extra>",
            ),
            row=row,
            col=col,
        )
        fig.update_xaxes(range=[year_min, year_max], row=row, col=col)

    fig.update_layout(
        paper_bgcolor=SITE_LAYOUT["paper_bgcolor"],
        plot_bgcolor=SITE_LAYOUT["plot_bgcolor"],
        font=SITE_LAYOUT["font"],
        width=CHART_WIDTH,
        height=210 * n_rows,
        title=dict(
            text="New genes entering the literature by type",
            font=dict(family=SITE_FONT, size=FONT_TITLE, color=SITE_PURPLE_DEEP),
            x=0.33,
            xanchor="left",
        ),
        # margin=dict(l=24, r=24, t=60, b=20),
    )
    fig.update_xaxes(
        gridcolor=SITE_GRID,
        linecolor=SITE_GRID,
        tickfont=dict(size=FONT_TICK, color=SITE_INK),
    )
    fig.update_yaxes(
        gridcolor=SITE_GRID,
        linecolor=SITE_GRID,
        tickfont=dict(size=FONT_TICK, color=SITE_INK),
    )
    fig.update_annotations(font=dict(family=SITE_FONT, size=FONT_PANEL, color=SITE_INK))

    return fig


def main():
    fig = make_fig()
    # OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(OUTPUT_PATH1, scale=2)
    fig.write_image(OUTPUT_PATH2)
    print(f"wrote {OUTPUT_PATH1}")


if __name__ == "__main__":
    main()
