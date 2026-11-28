"""
Publication activity by gene age, across gene types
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
DATA_PATH = BASE_DIR / "data/analysis/years_of_publication.csv"
OUTPUT_PATH1 = BASE_DIR / "docs/assets/charts/years_active_age_distribution.png"
OUTPUT_PATH2 = BASE_DIR / "docs/assets/charts/years_active_age_distribution.svg"


GENE_TYPES = ["protein-coding", "pseudo", "tRNA", "rRNA", "ncRNA", "snRNA", "snoRNA"]
N_COLS = 4
N_ROWS = -(-len(GENE_TYPES) // N_COLS)


def make_fig():
    df = pd.read_csv(DATA_PATH)
    dff = df[df["tax_id"] == 9606]

    fig = make_subplots(
        rows=N_ROWS,
        cols=N_COLS,
        subplot_titles=GENE_TYPES,
        vertical_spacing=0.18,
        horizontal_spacing=0.05,
        x_title="number of years",
        y_title="percentage of publications",
    )

    x_min = dff["diff_years"].min()
    x_max = dff["diff_years"].max()

    for i, gtype in enumerate(GENE_TYPES):
        row, col = i // N_COLS + 1, i % N_COLS + 1
        sub = dff[dff["type_of_gene"] == gtype]

        fig.add_trace(
            go.Histogram(
                x=sub["diff_years"],
                y=sub["nb_pubmed_id"],
                histfunc="sum",
                histnorm="percent",
                xbins=dict(start=x_min, end=x_max, size=2),
                marker_color=gene_type_colors(gtype)[0],
                showlegend=False,
            ),
            row=row,
            col=col,
        )
        fig.update_xaxes(range=[x_min, x_max], row=row, col=col)
        fig.update_yaxes(row=row, col=col)

    fig.update_layout(
        paper_bgcolor=SITE_LAYOUT["paper_bgcolor"],
        plot_bgcolor=SITE_LAYOUT["plot_bgcolor"],
        width=CHART_WIDTH,
        height=200 * N_ROWS,
        title=dict(
            text="Publication activity by gene age, across gene types",
            font=dict(family=SITE_FONT, size=FONT_TITLE, color=SITE_PURPLE_DEEP),
            x=0.5,
            xanchor="center",
        ),
        font=dict(family=SITE_FONT, color=SITE_INK, size=FONT_BASE),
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
