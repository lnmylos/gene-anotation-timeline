"""Shared Plotly style constants for the docs/index.qmd chart scripts."""

LAYOUT = dict(
    paper_bgcolor="#F5F5F5",
    plot_bgcolor="#FFFFFF",
    font=dict(
        family="Federo, Georgia, serif",
        color="#1F2937",
        size=13,
    ),
    title=dict(
        font=dict(
            family="Federo, Georgia, serif",
            size=18,
            color="#1F2937",
        )
    ),
    xaxis=dict(
        gridcolor="#E5E7EB",
        linecolor="#E5E7EB",
        tickfont=dict(
            family="Federo, Georgia, serif",
            size=11,
            color="#5F5E5A",
        ),
        title_font=dict(family="Federo, Georgia, serif", size=12, color="#5F5E5A"),
    ),
    yaxis=dict(
        gridcolor="#E5E7EB",
        linecolor="#E5E7EB",
        tickfont=dict(family="Federo, Georgia, serif", size=11, color="#5F5E5A"),
        title_font=dict(family="Federo, Georgia, serif", size=12, color="#5F5E5A"),
    ),
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        font=dict(family="Federo, Georgia, serif", size=11, color="#5F5E5A"),
    ),
    margin=dict(l=48, r=24, t=48, b=48),
)

INK = "#1F2937"
GRAY = "#9CA3AF"

# Site palette, from lnmylos.github.io/custom.scss
SITE_PURPLE = "#800080"
SITE_PURPLE_DEEP = "#660066"
SITE_TEAL = "#0F8A8A"
SITE_OLIVE = "#A3A329"
SITE_YELLOW_PALE = "#F1F1B1"
SITE_PAPER = "#F8F2F8"
SITE_INK = "#1E252C"
SITE_GRID = "#E8DEE8"
SITE_FONT = "Open Sans, -apple-system, Helvetica Neue, Arial, sans-serif"

# Triadic hue per gene class, shared by every chart that shows gene types so a
# type keeps the same color across the post.
SITE_NEUTRAL = "#8A7F8A"
_GENE_CLASS_HUE = {
    "protein-coding": SITE_PURPLE,
    "pseudo": SITE_OLIVE,
    "unknown": SITE_NEUTRAL,
    "other": SITE_NEUTRAL,
}


def gene_class_hue(gene_type):
    """Purple = protein-coding, olive = pseudo, gray = unknown/other, teal =
    every RNA gene type (ncRNA, rRNA, tRNA, etc)."""
    return _GENE_CLASS_HUE.get(gene_type, SITE_TEAL)


def hex_to_rgba(hex_color, alpha):
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r}, {g}, {b}, {alpha})"


REGULATORY_RNA = {"ncRNA", "snRNA", "snoRNA", "scRNA"}
SITE_YELLOW_DEEP = "#EBD72B"


def gene_type_colors(gene_type):
    """Return (strong, soft) colors for a gene type: strong for lines/bars, soft (rgba) for area fills."""
    if gene_type in REGULATORY_RNA:
        return SITE_YELLOW_DEEP, hex_to_rgba(SITE_YELLOW_PALE, 0.8)
    hue = gene_class_hue(gene_type)
    return hue, hex_to_rgba(hue, 0.15)


# Shared sizing so text is the same size across figures.
CHART_WIDTH = 800
FONT_TITLE = 18
FONT_BASE = 12
FONT_PANEL = 12  # subplot titles / tile labels
FONT_TICK = 10


SITE_LAYOUT = dict(
    paper_bgcolor=SITE_PAPER,
    plot_bgcolor=SITE_PAPER,
    font=dict(family=SITE_FONT, color=SITE_INK, size=13),
    title=dict(font=dict(family=SITE_FONT, size=18, color=SITE_PURPLE_DEEP)),
    xaxis=dict(gridcolor=SITE_GRID, linecolor=SITE_GRID),
    yaxis=dict(gridcolor=SITE_GRID, linecolor=SITE_GRID),
    margin=dict(l=48, r=24, t=48, b=48),
)
