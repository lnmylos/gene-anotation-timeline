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

PLOTLY_COLORS = [
    "#F87171",  # Red-Rose (primary)
    "#0F6E56",  # Deep Teal (secondary)
    "#FBBF24",  # Soft Amber (tertiary)
    "#8B5CF6",  # Lavender (highlight)
    "#9CA3AF",  # Warm Gray (neutral)
    "#FECACA",  # Red-Rose-200
    "#5DCAA5",  # Teal-200
    "#FDE68A",  # Amber-100
    "#DDD6FE",  # Lavender-200
    "#E5E7EB",  # Warm Gray-200
]