"""
Gene types frequency in humans treemap
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from chart_style import (
    SITE_FONT,
    SITE_INK,
    SITE_LAYOUT,
    SITE_PURPLE_DEEP,
    gene_class_hue,
)

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/qa_kpi/info_gene_info_type_genes.csv"
OUTPUT_PATH1 = BASE_DIR / "docs/assets/charts/gene_type_treemap.png"
OUTPUT_PATH2 = BASE_DIR / "docs/assets/charts/gene_type_treemap.svg"

MAX_TINT = 0.6  # smallest tile in a class is mixed 60% toward white


def hex_to_rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def tint(hex_color, t):
    """Mix hex_color toward white by fraction t (0 = unchanged, 1 = white)."""
    rgb = [round(c + (255 - c) * t) for c in hex_to_rgb(hex_color)]
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def text_color_for(hex_color):
    r, g, b = hex_to_rgb(hex_color)
    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    return "#FFFFFF" if luminance < 0.5 else SITE_INK


def tile_colors_by_class(types):
    """types is ordered largest to smallest; shade within each hue by rank."""
    hues = [gene_class_hue(t) for t in types]
    members = {}
    for i, hue in enumerate(hues):
        members.setdefault(hue, []).append(i)
    colors = [None] * len(types)
    for hue, idxs in members.items():
        for rank, i in enumerate(idxs):
            t = MAX_TINT * rank / (len(idxs) - 1) if len(idxs) > 1 else 0
            colors[i] = tint(hue, t)
    return colors


def make_fig():
    df = pd.read_csv(DATA_PATH)
    df = df[df["type_of_gene"] != "biological-region"]
    df = df.sort_values("9606", ascending=False)

    tile_colors = tile_colors_by_class(list(df["type_of_gene"]))
    text_colors = [text_color_for(c) for c in tile_colors]

    trace = go.Treemap(
        labels=df["type_of_gene"],
        parents=[""] * len(df["type_of_gene"]),
        values=df["9606"],
        name="Human gene types",
        marker=dict(colors=tile_colors),
        textinfo="label+value",
        insidetextfont=dict(size=12, color=text_colors),
        textposition="middle center",
        pathbar=dict(visible=False),
    )

    fig = go.Figure(data=[trace], layout=SITE_LAYOUT)
    fig.update_layout(
        width=800,
        height=400,
        margin=dict(l=24, r=24, t=20, b=16),
        title=dict(
            text="Gene types frequency in humans",
            font=dict(family=SITE_FONT, size=18, color=SITE_PURPLE_DEEP),
            x=0.5,
            xanchor="center",
            y=0.97,
            yanchor="top",
        ),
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
