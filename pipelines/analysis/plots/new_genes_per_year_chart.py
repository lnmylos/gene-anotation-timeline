"""
New genes entering the literature each year
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from chart_style import (
    SITE_FONT,
    SITE_LAYOUT,
    SITE_PURPLE,
    SITE_PURPLE_DEEP,
    SITE_TEAL,
    hex_to_rgba,
)

from chart_style import CHART_WIDTH, FONT_BASE, FONT_PANEL, FONT_TICK, FONT_TITLE

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/analysis/published_genes_yr_by_type.csv"
OUTPUT_PATH1 = BASE_DIR / "docs/assets/charts/new_genes_per_year.png"
OUTPUT_PATH2 = BASE_DIR / "docs/assets/charts/new_genes_per_year.svg"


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
            marker_color=SITE_PURPLE,
            line=dict(color=SITE_PURPLE),
            mode="lines+markers",
            showlegend=False,
        )
    )

    fig.update_layout(SITE_LAYOUT)
    # Highlight 1990-2003 (Human Genome Project era) in the hero teal
    fig.add_vrect(
        x0=1990,
        x1=2003,
        fillcolor=hex_to_rgba(SITE_TEAL, 0.18),
        line_width=0,
        layer="below",
    )
    fig.update_layout(
        width=CHART_WIDTH,
        height=400,
        title=dict(
            text="New genes entering the literature each year",
            font=dict(family=SITE_FONT, size=FONT_TITLE, color=SITE_PURPLE_DEEP),
            x=0.26,
            xanchor="left",
            y=0.97,
            yanchor="top",
        ),
        margin=dict(l=24, r=24, t=44, b=16),
    )
    fig.update_xaxes(
        tickfont=dict(size=FONT_TICK),
        title_text="year",
        title_font=dict(size=FONT_BASE),
    )
    fig.update_yaxes(
        tickfont=dict(size=FONT_TICK),
        title_text="nb genes",
        title_font=dict(size=FONT_BASE),
    )
    return fig


def main():
    fig = make_fig()
    # OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(OUTPUT_PATH1, scale=2)
    fig.write_image(OUTPUT_PATH2)
    print(f"wrote {OUTPUT_PATH1}")


if __name__ == "__main__":
    main()
