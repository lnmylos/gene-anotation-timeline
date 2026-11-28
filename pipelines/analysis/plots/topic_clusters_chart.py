"""
What human gene research has talked about, 1970-2024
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
    SITE_OLIVE,
    SITE_PURPLE,
    SITE_PURPLE_DEEP,
    SITE_TEAL,
    SITE_YELLOW_DEEP,
    SITE_YELLOW_PALE,
    hex_to_rgba,
)

BASE_DIR = Path(__file__).resolve().parents[3]
CLUSTER_BY_PERIOD_PATH = BASE_DIR / "data/analysis/cluster_by_period.csv"
CLUSTER_NAMES_PATH = BASE_DIR / "data/analysis/parent_cluster_names.csv"
OUTPUT_PATH1 = BASE_DIR / "docs/assets/charts/topic_clusters.png"
OUTPUT_PATH2 = BASE_DIR / "docs/assets/charts/topic_clusters.svg"


PERIOD_ORDER = [
    "1970s",
    "1980s",
    "1990s",
    "2000-2004",
    "2005-2009",
    "2010-2014",
    "2015-2019",
    "2020-2024",
]

TICK_SUBSET = ["1970s", "1990s", "2010-2014", "2020-2024"]

# Panels whose largest share is below this (as a fraction) use a y tick format with one decimal
SMALL_RANGE_MAX = 0.03

CATEGORY_NAMES = {
    0: "Cell signaling, kinases, microRNAs & cancer",
    1: "Muscle, mitochondrial & amyloid disorders",
    2: "Neurodegenerative & psychiatric genetics",
    3: "Solid tumor oncology",
    4: "Diabetes & endocrine disease",
    5: "Immunology & hematologic malignancy",
    6: "Reproductive & placental biology",
    7: "HIV & viral infection",
    8: "Rheumatic & bone disease",
    9: "Metabolic & lipid disorders",
    10: "Coagulation & hematologic factors",
    11: "E. coli molecular biology (classic)",
    12: "Yeast genetics (classic)",
    13: "Lung cancer",
    14: "Pharmacogenomics",
    15: "Gene regulation in model organisms",
    16: "Hereditary deafness",
    17: "Head & neck / oral carcinoma",
    18: "Hemoglobinopathies (thalassemia)",
    19: "Skin & dermatological disease",
}

# One color per row of panels
ORCHID = "#B04DB0"
ROW_COLORS = [
    (SITE_PURPLE, hex_to_rgba(SITE_PURPLE, 0.15)),
    (SITE_TEAL, hex_to_rgba(SITE_TEAL, 0.15)),
    (SITE_OLIVE, hex_to_rgba(SITE_OLIVE, 0.2)),
    (SITE_YELLOW_DEEP, hex_to_rgba(SITE_YELLOW_PALE, 0.8)),
    (ORCHID, hex_to_rgba(ORCHID, 0.15)),
]
N_COLS = 4
N_ROWS = -(-len(CATEGORY_NAMES) // N_COLS)


def make_fig():
    cbp = pd.read_csv(CLUSTER_BY_PERIOD_PATH)
    cbp["period"] = pd.Categorical(cbp["period"], categories=PERIOD_ORDER, ordered=True)
    cbp = cbp.sort_values(["parent_cluster", "period"])
    cbp["category"] = cbp["parent_cluster"].map(CATEGORY_NAMES)

    names_df = pd.read_csv(CLUSTER_NAMES_PATH)
    total_size = names_df.set_index("parent_cluster")["size"].to_dict()

    ordered_clusters = sorted(
        CATEGORY_NAMES.keys(), key=lambda c: -total_size.get(c, 0)
    )

    fig = make_subplots(
        rows=N_ROWS,
        cols=N_COLS,
        subplot_titles=[CATEGORY_NAMES[c] for c in ordered_clusters],
        vertical_spacing=0.08,
        horizontal_spacing=0.07,
    )

    for i, cluster_id in enumerate(ordered_clusters):
        row = i // N_COLS + 1
        col = i % N_COLS + 1

        sub = cbp[cbp["parent_cluster"] == cluster_id].sort_values("period")
        line_color, fill_color = ROW_COLORS[(row - 1) % len(ROW_COLORS)]

        fig.add_trace(
            go.Scatter(
                x=sub["period"],
                y=sub["pct"],
                mode="lines+markers",
                line=dict(color=line_color, width=2.5),
                fill="tozeroy",
                fillcolor=fill_color,
                showlegend=False,
                hovertemplate="%{x}: %{y:.1%}<extra></extra>",
            ),
            row=row,
            col=col,
        )

        # Small-range panels (max below 3%) get one decimal.
        y_tickformat = ".1%" if sub["pct"].max() < SMALL_RANGE_MAX else ".0%"

        # fig.update_yaxes(showticklabels=(col == 1), row=row, col=col)
        fig.update_yaxes(
            showticklabels=True,
            tickformat=y_tickformat,
            rangemode="tozero",
            row=row,
            col=col,
        )
        fig.update_xaxes(
            showticklabels=(row == N_ROWS),
            tickangle=0,
            tickvals=TICK_SUBSET,
            row=row,
            col=col,
        )

    fig.update_layout(
        paper_bgcolor=SITE_LAYOUT["paper_bgcolor"],
        plot_bgcolor=SITE_LAYOUT["plot_bgcolor"],
        width=1400,
        height=220 * N_ROWS,
        showlegend=False,
        title=dict(
            text="What human gene research has talked about, 1970-2024",
            font=dict(family=SITE_FONT, size=18, color=SITE_PURPLE_DEEP),
            x=0.0,
            xanchor="left",
            pad=dict(l=8),
        ),
        font=dict(family=SITE_FONT, color=SITE_INK, size=11),
        margin=dict(t=80, l=40, r=20, b=40),
    )
    fig.update_xaxes(
        gridcolor=SITE_GRID,
        linecolor=SITE_GRID,
        tickfont=dict(size=10, color=SITE_INK),
    )
    fig.update_yaxes(
        gridcolor=SITE_GRID,
        linecolor=SITE_GRID,
        tickfont=dict(size=10, color=SITE_INK),
    )
    fig.update_annotations(font=dict(family=SITE_FONT, size=12, color=SITE_INK))

    return fig


def main():
    fig = make_fig()
    # OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(OUTPUT_PATH1, scale=2)
    fig.write_image(OUTPUT_PATH2)
    print(f"wrote {OUTPUT_PATH1}")


if __name__ == "__main__":
    main()
