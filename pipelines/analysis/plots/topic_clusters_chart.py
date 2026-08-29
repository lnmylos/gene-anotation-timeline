"""
What human gene research has talked about, 1970-2024
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chart_style import INK, LAYOUT

BASE_DIR = Path(__file__).resolve().parents[3]
CLUSTER_BY_PERIOD_PATH = BASE_DIR / "data/analysis/cluster_by_period.csv"
CLUSTER_NAMES_PATH = BASE_DIR / "data/analysis/parent_cluster_names.csv"
OUTPUT_PATH = BASE_DIR / "docs/assets/charts/topic_clusters.png"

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

CATEGORY_NAMES = {
    0: "Cancer mechanisms & molecular techniques",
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

COLOR_MAIN = INK
FILL_COLOR = "rgba(31, 41, 55, 0.10)"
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
        horizontal_spacing=0.04,
    )

    for i, cluster_id in enumerate(ordered_clusters):
        row = i // N_COLS + 1
        col = i % N_COLS + 1

        sub = cbp[cbp["parent_cluster"] == cluster_id].sort_values("period")

        fig.add_trace(
            go.Scatter(
                x=sub["period"],
                y=sub["pct"],
                mode="lines+markers",
                line=dict(color=COLOR_MAIN, width=2.5),
                fill="tozeroy",
                fillcolor=FILL_COLOR,
                showlegend=False,
                hovertemplate="%{x}: %{y:.1%}<extra></extra>",
            ),
            row=row,
            col=col,
        )

        fig.update_yaxes(showticklabels=(col == 1), row=row, col=col)
        fig.update_xaxes(
            showticklabels=(row == N_ROWS),
            tickangle=0,
            tickvals=TICK_SUBSET,
            row=row,
            col=col,
        )

    fig.update_layout(
        paper_bgcolor=LAYOUT["paper_bgcolor"],
        plot_bgcolor=LAYOUT["plot_bgcolor"],
        width=1400,
        height=220 * N_ROWS,
        showlegend=False,
        title=dict(
            text="What human gene research has talked about, 1970–2024",
            font=dict(family="Federo, Georgia, serif", size=16, color="#1F2937"),
            x=0.0,
            xanchor="left",
        ),
        font=dict(family="Federo, Georgia, serif", color="#1F2937", size=11),
        margin=dict(t=80, l=40, r=20, b=40),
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
        font=dict(family="Federo, Georgia, serif", size=11, color="#1F2937")
    )

    return fig


def main():
    fig = make_fig()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(OUTPUT_PATH)
    print(f"wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
