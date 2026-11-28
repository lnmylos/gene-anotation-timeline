"""
Concentration of research attention on protein-coding genes (Gini).
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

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
DATA_PATH = BASE_DIR / "data/analysis/gini_by_year.csv"
OUTPUT_PATH1 = BASE_DIR / "docs/assets/charts/gini_concentration.png"
OUTPUT_PATH2 = BASE_DIR / "docs/assets/charts/gini_concentration.svg"


def make_fig():
    df = pd.read_csv(DATA_PATH)
    dff = df[df["type_of_gene"] == "protein-coding"]

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Scatter(
            x=dff["year"],
            y=dff["gini"],
            name="Gini coefficient",
            marker_color=SITE_PURPLE,
            line=dict(color=SITE_PURPLE),
            mode="lines+markers",
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=dff["year"],
            y=dff["top10_share"],
            name="Top 10 genes' share of papers (%)",
            marker_color=SITE_TEAL,
            line=dict(color=SITE_TEAL),
            mode="lines+markers",
        ),
        secondary_y=True,
    )
    fig.add_vrect(
        x0=1960,
        x1=1980,
        fillcolor=hex_to_rgba("#B6B6B4", 0.25),
        line_width=0,
        layer="below",
    )
    fig.update_layout(SITE_LAYOUT)
    fig.update_layout(
        width=CHART_WIDTH,
        height=400,
        title=dict(
            text="Concentration of research attention on protein-coding genes",
            font=dict(family=SITE_FONT, size=FONT_TITLE, color=SITE_PURPLE_DEEP),
            x=0.0,
            xanchor="left",
        ),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    # Color each y-axis title and ticks like its series.
    fig.add_vrect(
        x0=1990,
        x1=2003,
        fillcolor=hex_to_rgba(SITE_TEAL, 0.18),
        line_width=0,
        layer="below",
        annotation_text="Human Genome Project",
        annotation_position="top left",
    )

    fig.update_xaxes(tickfont=dict(size=FONT_TICK))
    fig.update_yaxes(
        title_text="Gini coefficient",
        title_font=dict(color=SITE_PURPLE),
        tickfont=dict(size=FONT_TICK, color=SITE_PURPLE),
        secondary_y=False,
    )
    fig.update_yaxes(
        title_text="Top 10 share (%)",
        title_font=dict(color=SITE_TEAL),
        tickfont=dict(size=FONT_TICK, color=SITE_TEAL),
        showgrid=False,
        secondary_y=True,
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
