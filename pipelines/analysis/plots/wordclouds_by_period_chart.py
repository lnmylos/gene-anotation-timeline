"""Word clouds of top publication-title words, one per time period."""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import pandas as pd
from wordcloud import WordCloud

from matplotlib.colors import LinearSegmentedColormap

from chart_style import (
    SITE_INK,
    SITE_OLIVE,
    SITE_PAPER,
    SITE_PURPLE_DEEP,
    SITE_TEAL,
)

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data/analysis/top_words_by_period.csv"
FONT_PATH = BASE_DIR / "docs/assets/fonts/Federo-Regular.ttf"
OUTPUT_PATH = BASE_DIR / "docs/assets/charts/word_clouds_by_period.png"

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

N_COLS = 4
N_ROWS = -(-len(PERIOD_ORDER) // N_COLS)


# olive (rare) -> teal -> deep purple (frequent). Lightness falls steadily, so
# the scale stays ordered. Pale yellow, used in the heatmap, is unreadable as
# text on the lilac background, hence olive for the low end.
CMAP = LinearSegmentedColormap.from_list(
    "triadic_freq", [SITE_OLIVE, SITE_TEAL, SITE_PURPLE_DEEP]
)


def make_color_func(freqs):
    max_count = max(freqs.values())
    min_count = min(freqs.values())
    span = max(max_count - min_count, 1)

    def color_func(word, font_size, position, orientation, random_state=None, **kwargs):
        t = (freqs[word] - min_count) / span
        r, g, b, _ = CMAP(t)
        return f"rgb({round(r * 255)},{round(g * 255)},{round(b * 255)})"

    return color_func


def make_fig():
    df = pd.read_csv(DATA_PATH)
    font_prop = fm.FontProperties(fname=str(FONT_PATH))

    fig, axes = plt.subplots(N_ROWS, N_COLS, figsize=(16, 8))
    fig.patch.set_facecolor(SITE_PAPER)

    for i, period in enumerate(PERIOD_ORDER):
        row, col = divmod(i, N_COLS)
        ax = axes[row][col]

        sub = df[df["period"] == period]
        freqs = dict(zip(sub["word"], sub["count"]))

        wc = WordCloud(
            width=700,
            height=500,
            background_color=SITE_PAPER,
            font_path=str(FONT_PATH),
            prefer_horizontal=1.0,
            relative_scaling=0.5,
            max_words=20,
            color_func=make_color_func(freqs),
        ).generate_from_frequencies(freqs)

        ax.imshow(wc, interpolation="bilinear")
        ax.set_title(period, fontproperties=font_prop, fontsize=24, color=SITE_PURPLE_DEEP, pad=12)
        ax.axis("off")

    for i in range(len(PERIOD_ORDER), N_ROWS * N_COLS):
        row, col = divmod(i, N_COLS)
        axes[row][col].axis("off")

    fig.tight_layout()
    fig.subplots_adjust(hspace=0.1, wspace=0.15, bottom=0.1)

    # Key for the color: frequency of the word within its own period.
    cbar_ax = fig.add_axes([0.38, 0.04, 0.24, 0.018])
    gradient = [[i / 255 for i in range(256)]]
    cbar_ax.imshow(gradient, aspect="auto", cmap=CMAP)
    cbar_ax.set_yticks([])
    cbar_ax.set_xticks([0, 255])
    cbar_ax.set_xticklabels(["less frequent", "more frequent"])
    cbar_ax.tick_params(length=0, labelsize=11, colors=SITE_INK)
    for spine in cbar_ax.spines.values():
        spine.set_visible(False)
    return fig


def main():
    fig = make_fig()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH, dpi=300, facecolor=SITE_PAPER)
    print(f"wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()