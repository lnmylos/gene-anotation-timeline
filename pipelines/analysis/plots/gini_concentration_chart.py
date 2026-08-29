"""
Concentration of research attention on protein-coding genes (Gini).
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chart_style import GRAY, INK, LAYOUT

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/analysis/gini_by_year.csv"
OUTPUT_PATH = BASE_DIR / "docs/assets/charts/gini_concentration.png"


def make_fig():
    df = pd.read_csv(DATA_PATH)
    dff = df[df["type_of_gene"] == "protein-coding"]

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Scatter(
            x=dff["year"],
            y=dff["gini"],
            name="Gini coefficient",
            marker_color=INK,
            line=dict(color=INK),
            mode="lines+markers",
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=dff["year"],
            y=dff["top10_share"],
            name="Top 10 genes' share of papers (%)",
            marker_color=GRAY,
            line=dict(color=GRAY, dash="dash"),
            mode="lines+markers",
        ),
        secondary_y=True,
    )

    fig.update_layout(LAYOUT)
    fig.update_layout(
        width=1400,
        height=520,
        title=dict(
            text="Concentration of research attention on protein-coding genes",
            font=dict(family="Federo, Georgia, serif", size=16, color="#1F2937"),
            x=0.0,
            xanchor="left",
        ),
    )
    fig.update_yaxes(title_text="Gini coefficient", secondary_y=False)
    fig.update_yaxes(title_text="Top 10 share (%)", secondary_y=True)

    return fig


def main():
    fig = make_fig()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(OUTPUT_PATH)
    print(f"wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
