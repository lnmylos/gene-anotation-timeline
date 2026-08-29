"""
Generate numbered static PNG frames of the hero cumulative-publications
chart, one per closeread scroll beat, for each different marker/highlighted
time period, driven by frames.yml.
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import yaml

BASE_DIR = Path(__file__).resolve().parents[4]
CONFIG_PATH = Path(__file__).resolve().parent / "frames.yml"

LINE_COLOR = "#000000"
FILL_COLOR = "#ffffff"
HIGHLIGHT_COLOR = "#6e063d"
MARKER_COLOR = "#6e063d"


def make_frame(
    dff,
    title,
    width,
    height,
    highlight_start=None,
    highlight_end=None,
):
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=dff["year"],
            y=dff["cumulative_publications"],
            mode="lines+markers",
            marker_color=LINE_COLOR,
            fill="tozeroy",
            fillcolor=FILL_COLOR,
            showlegend=False,
        )
    )

    if highlight_start is not None and highlight_end is not None:
        fig.add_vrect(
            x0=highlight_start,
            x1=highlight_end,
            fillcolor=HIGHLIGHT_COLOR,
            opacity=0.1,
            line_width=1,
        )

    fig.update_layout(
        width=width,
        height=height,
        paper_bgcolor="#FAFAF8",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=56, r=32, t=48, b=48),
        font=dict(family="Federo, Georgia, serif", color="#1F2937", size=12),
        title=dict(
            text=title,
            font=dict(family="Federo, Georgia, serif", size=16, color="#1F2937"),
            x=0.0,
            xanchor="left",
        ),
    )
    fig.update_yaxes(
        gridcolor="#F3F4F6",
        linecolor="#E5E7EB",
        zeroline=False,
        tickformat=".2s",
        title=None,
    )
    fig.update_xaxes(gridcolor="#F3F4F6", linecolor="#E5E7EB")

    return fig


def main():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        config = yaml.safe_load(f)

    df = pd.read_csv(BASE_DIR / config["base_data"])
    dff = df[df["tax_id"] == 9606]

    milestone_years = [
        y
        for frame in config["frames"]
        for y in (frame.get("highlight_start"), frame.get("highlight_end"))
        if y is not None
    ]
    year_start = min([dff["year"].min(), *milestone_years])
    year_end = dff["year"].max()

    dff = (
        dff.set_index("year")
        .reindex(range(year_start, year_end + 1))
        .rename_axis("year")
        .reset_index()
    )
    dff["cumulative_publications"] = dff["cumulative_publications"].ffill().fillna(0)

    output_dir = BASE_DIR / config["output_dir"]
    output_dir.mkdir(parents=True, exist_ok=True)

    for frame in config["frames"]:
        fig = make_frame(
            dff,
            title=frame["title"],
            width=config["width"],
            height=config["height"],
            highlight_start=frame.get("highlight_start"),
            highlight_end=frame.get("highlight_end"),
        )
        out_path = output_dir / f"hero_{frame['id']:02d}.png"
        fig.write_image(out_path)
        print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
