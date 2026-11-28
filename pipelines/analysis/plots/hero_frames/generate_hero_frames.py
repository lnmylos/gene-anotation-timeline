"""
Generate numbered static PNG frames of the hero cumulative-publications
chart, one per closeread scroll part, for each different marker/highlighted
time period, driven by frames.yml.
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import yaml

BASE_DIR = Path(__file__).resolve().parents[4]
CONFIG_PATH = BASE_DIR / "docs" / "assets" / "hero_frames" / "frames.yml"

# Palette copied from lnmylos.github.io/custom.scss (site theme)
PURPLE = "#800080"
PURPLE_DEEP = "#660066"
TEAL = "#0F8A8A"
PAPER = "#F8F2F8"
INK = "#1E252C"
GRID = "#E8DEE8"
FONT = "Open Sans, -apple-system, Helvetica Neue, Arial, sans-serif"

# Milestone dots, stems and year labels. Off for now.
SHOW_MILESTONE_MARKERS = False

LINE_COLOR = INK
HIGHLIGHT_COLOR = TEAL
MARKER_COLOR = PURPLE


def make_frame(
    dff,
    title,
    width,
    height,
    highlight_start=None,
    highlight_end=None,
    marker_years=None,
    marker_labels=None,
    stem_height=0,
    label_angle=-65,
):
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=dff["year"],
            y=dff["cumulative_publications"],
            mode="lines",
            line=dict(color=LINE_COLOR, width=3),
            showlegend=False,
        )
    )

    if highlight_start is not None and highlight_end is not None:
        fig.add_vrect(
            x0=highlight_start,
            x1=highlight_end,
            fillcolor=HIGHLIGHT_COLOR,
            opacity=0.15,
            line_width=0,
        )

    if SHOW_MILESTONE_MARKERS and marker_years:
        y_by_year = dff.set_index("year")["cumulative_publications"]
        y0 = [y_by_year.loc[y] for y in marker_years]
        y1 = [y + stem_height for y in y0]
        labels = marker_labels or [str(y) for y in marker_years]

        stem_x, stem_y = [], []
        for x, base, top in zip(marker_years, y0, y1):
            stem_x += [x, x, None]
            stem_y += [base, top, None]
        fig.add_trace(
            go.Scatter(
                x=stem_x,
                y=stem_y,
                mode="lines",
                line=dict(color=MARKER_COLOR, width=1.5),
                showlegend=False,
                hoverinfo="skip",
            )
        )

        fig.add_trace(
            go.Scatter(
                x=marker_years,
                y=y1,
                mode="markers",
                marker=dict(
                    color=MARKER_COLOR,
                    size=10,
                    line=dict(color="#FFFFFF", width=1.5),
                ),
                showlegend=False,
                cliponaxis=False,
            )
        )

        for x, y, label in zip(marker_years, y1, labels):
            fig.add_annotation(
                x=x,
                y=y,
                text=label,
                textangle=label_angle,
                showarrow=False,
                xanchor="center",
                yanchor="bottom",
                yshift=4,
                font=dict(size=10, color=MARKER_COLOR),
            )

    fig.update_layout(
        width=width,
        height=height,
        paper_bgcolor=PAPER,
        plot_bgcolor=PAPER,
        margin=dict(l=56, r=32, t=48, b=48),
        font=dict(family=FONT, color=INK, size=12),
        title=dict(
            text=title,
            font=dict(family=FONT, size=18, color=PURPLE_DEEP),
            x=0.0,
            xanchor="left",
        ),
    )
    fig.update_yaxes(
        gridcolor=GRID,
        linecolor=GRID,
        zeroline=False,
        tickformat=".2s",
        title="number of papers",
    )
    fig.update_xaxes(gridcolor=GRID, linecolor=GRID, title="year")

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

    stem_height = dff["cumulative_publications"].max() * 0.06

    # output_dir is relative to the config file ("." = next to frames.yml)
    output_dir = (CONFIG_PATH.parent / config["output_dir"]).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    for frame in config["frames"]:
        milestones = frame.get("milestones") or []
        marker_years = frame.get("marker_years") or []
        if milestones and len(milestones) == len(marker_years):
            marker_labels = [m["year"] for m in milestones]
        else:
            marker_labels = [str(y) for y in marker_years]

        fig = make_frame(
            dff,
            title=frame["title"],
            width=config["width"],
            height=config["height"],
            highlight_start=frame.get("highlight_start"),
            highlight_end=frame.get("highlight_end"),
            marker_years=marker_years,
            marker_labels=marker_labels,
            stem_height=stem_height,
        )
        out_path = output_dir / f"hero_{frame['id']:02d}.png"
        out_svg = output_dir / f"hero_{frame['id']:02d}.svg"
        fig.write_image(out_path, scale=2)
        fig.write_image(out_svg)
        print(f"wrote {out_path} and {out_svg}")


if __name__ == "__main__":
    main()
