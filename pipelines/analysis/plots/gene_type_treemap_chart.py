"""
Gene types frequency in humans treemap
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from chart_style import LAYOUT

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/qa_kpi/info_gene_info_type_genes.csv"
OUTPUT_PATH = BASE_DIR / "docs/assets/charts/gene_type_treemap.png"

DARK = (31, 41, 55)  # #1F2937
LIGHT = (229, 231, 235)  # #E5E7EB


def gray_ramp(n):
    if n == 1:
        return ["#{:02x}{:02x}{:02x}".format(*DARK)]
    steps = []
    for i in range(n):
        t = i / (n - 1)
        rgb = tuple(round(DARK[c] + (LIGHT[c] - DARK[c]) * t) for c in range(3))
        steps.append("#{:02x}{:02x}{:02x}".format(*rgb))
    return steps


def make_fig():
    df = pd.read_csv(DATA_PATH)
    df = df[df["type_of_gene"] != "biological-region"]
    df = df.sort_values("9606", ascending=False)

    tile_colors = gray_ramp(len(df))
    text_colors = ["#FFFFFF" if i < len(df) / 2 else "#1F2937" for i in range(len(df))]

    trace = go.Treemap(
        labels=df["type_of_gene"],
        parents=[""] * len(df["type_of_gene"]),
        values=df["9606"],
        name="Human gene types",
        marker=dict(colors=tile_colors),
        textinfo="label+value",
        insidetextfont=dict(size=12, color=text_colors),
        textposition="middle center",
    )

    fig = go.Figure(data=[trace], layout=LAYOUT)
    fig.update_layout(
        width=1400,
        height=520,
        title=dict(
            text="Gene types frequency in humans",
            font=dict(family="Federo, Georgia, serif", size=18, color="#1F2937"),
            x=0.5,
            xanchor="center",
        ),
    )

    return fig


def main():
    fig = make_fig()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(OUTPUT_PATH)
    print(f"wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
