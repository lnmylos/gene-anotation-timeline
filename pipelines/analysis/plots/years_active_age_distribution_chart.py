"""
Publication activity by gene age, across gene types
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chart_style import INK, LAYOUT

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/analysis/years_of_publication.csv"
OUTPUT_PATH = BASE_DIR / "docs/assets/charts/years_active_age_distribution.png"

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
                marker_color=INK,
                showlegend=False,
            ),
            row=row,
            col=col,
        )
        fig.update_xaxes(range=[x_min, x_max], row=row, col=col)
        fig.update_yaxes(title="% of citations" if col == 1 else None, row=row, col=col)

    fig.update_layout(
        paper_bgcolor=LAYOUT["paper_bgcolor"],
        plot_bgcolor=LAYOUT["plot_bgcolor"],
        width=1400,
        height=220 * N_ROWS,
        title=dict(
            text="Publication activity by gene age, across gene types",
            font=dict(family="Federo, Georgia, serif", size=16, color="#1F2937"),
            x=0.0,
            xanchor="left",
        ),
        font=dict(family="Federo, Georgia, serif", color="#1F2937", size=11),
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
