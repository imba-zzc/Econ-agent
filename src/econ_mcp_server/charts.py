from __future__ import annotations

from html import escape
from typing import Any

from .transforms import clean_observations


def _format_value(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def make_line_chart_svg(
    series: dict[str, list[dict[str, Any]]],
    title: str = "Macro Time Series",
    width: int = 900,
    height: int = 520,
) -> str:
    """Create a lightweight SVG line chart for memo artifacts."""
    margin_left = 72
    margin_right = 32
    margin_top = 56
    margin_bottom = 76
    plot_width = width - margin_left - margin_right
    plot_height = height - margin_top - margin_bottom

    cleaned = {name: clean_observations(rows) for name, rows in series.items()}
    dates = sorted({row["date"] for rows in cleaned.values() for row in rows})
    values = [
        row["value"]
        for rows in cleaned.values()
        for row in rows
        if row["value"] is not None
    ]
    if not dates or not values:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
            f'<text x="24" y="32">No plottable data for {escape(title)}</text></svg>'
        )

    y_min = min(values)
    y_max = max(values)
    if y_min == y_max:
        y_min -= 1.0
        y_max += 1.0
    padding = (y_max - y_min) * 0.08
    y_min -= padding
    y_max += padding

    date_index = {date_text: i for i, date_text in enumerate(dates)}
    x_denominator = max(1, len(dates) - 1)

    def x_position(date_text: str) -> float:
        return margin_left + plot_width * date_index[date_text] / x_denominator

    def y_position(value: float) -> float:
        return margin_top + plot_height * (1.0 - (value - y_min) / (y_max - y_min))

    colors = [
        "#1f77b4",
        "#d62728",
        "#2ca02c",
        "#9467bd",
        "#8c564b",
        "#e377c2",
        "#7f7f7f",
    ]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        "<style>",
        ".axis{stroke:#3f4752;stroke-width:1}.grid{stroke:#d7dbe0;stroke-width:1}",
        ".label{font:12px Arial,sans-serif;fill:#3f4752}",
        ".title{font:18px Arial,sans-serif;font-weight:700;fill:#1f2733}",
        ".legend{font:12px Arial,sans-serif;fill:#1f2733}",
        "</style>",
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text class="title" x="{margin_left}" y="32">{escape(title)}</text>',
    ]

    for i in range(5):
        y = margin_top + plot_height * i / 4
        value = y_max - (y_max - y_min) * i / 4
        parts.append(f'<line class="grid" x1="{margin_left}" x2="{width - margin_right}" y1="{y}" y2="{y}"/>')
        parts.append(f'<text class="label" x="12" y="{y + 4}">{escape(_format_value(value))}</text>')

    parts.append(
        f'<line class="axis" x1="{margin_left}" x2="{width - margin_right}" '
        f'y1="{height - margin_bottom}" y2="{height - margin_bottom}"/>'
    )
    parts.append(
        f'<line class="axis" x1="{margin_left}" x2="{margin_left}" '
        f'y1="{margin_top}" y2="{height - margin_bottom}"/>'
    )

    if dates:
        tick_indexes = sorted({0, len(dates) // 2, len(dates) - 1})
        for index in tick_indexes:
            date_text = dates[index]
            x = x_position(date_text)
            parts.append(f'<text class="label" text-anchor="middle" x="{x}" y="{height - 36}">{escape(date_text)}</text>')

    for color_index, (name, rows) in enumerate(cleaned.items()):
        points = []
        for row in rows:
            if row["value"] is None:
                continue
            points.append(f'{x_position(row["date"]):.2f},{y_position(row["value"]):.2f}')
        if not points:
            continue
        color = colors[color_index % len(colors)]
        parts.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="2.5" '
            f'points="{" ".join(points)}"/>'
        )
        legend_x = margin_left + (color_index % 3) * 250
        legend_y = height - 16 - (color_index // 3) * 18
        parts.append(f'<line x1="{legend_x}" x2="{legend_x + 22}" y1="{legend_y - 4}" y2="{legend_y - 4}" stroke="{color}" stroke-width="3"/>')
        parts.append(f'<text class="legend" x="{legend_x + 30}" y="{legend_y}">{escape(name)}</text>')

    parts.append("</svg>")
    return "\n".join(parts)

