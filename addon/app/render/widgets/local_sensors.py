"""Indoors widget — temperature, humidity, CO₂ and AQI readings.

Missing values render as an em dash. The display battery is shown in the
version badge in the top-right corner of every page.
"""

from __future__ import annotations

from PIL import Image, ImageDraw

from ...sources.local_sensors import LocalSensors
from ..fonts import draw_crisp_text, font
from .base import Box


def _fmt(value, suffix: str, fmt: str = "{:.0f}") -> str:
    if value is None:
        return "—"
    return fmt.format(value) + suffix


def _draw_metric(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    label: str,
    value: str,
    max_width: int,
) -> None:
    """Render a labeled metric (label small on top, value big below)."""
    label_f = font(13)
    size = 22
    value_f = font(size, bold=True)
    while draw.textlength(value, font=value_f) > max_width and size > 10:
        size -= 1
        value_f = font(size, bold=True)
    draw_crisp_text(draw, (x, y), label, label_f)
    draw.text((x, y + 14), value, font=value_f, fill=0)


def render(
    sensors: LocalSensors,
    img: Image.Image,
    box: Box,
    co2: float | None = None,
    aqi: float | None = None,
) -> None:
    draw = ImageDraw.Draw(img)
    draw.text((box.x + 8, box.y + 4), "Indoors", font=font(20, bold=True), fill=0)

    # Centre two rows of metrics in the space below the title.
    bottom_pad = 8
    content_top = box.y + 32
    content_h = box.h - 32 - bottom_pad
    row_h = 39
    top_y = content_top + max(0, (content_h - 2 * row_h) // 2)
    side_inset = 10
    metric_w = (box.w - 2 * side_inset) // 2
    metric_x = box.x + side_inset

    _draw_metric(draw, metric_x, top_y, "Temp", _fmt(sensors.indoor_temp, "°C"), metric_w - 4)
    _draw_metric(draw, metric_x + metric_w, top_y, "Hum.", _fmt(sensors.indoor_hum, "%"), metric_w - 4)
    _draw_metric(draw, metric_x, top_y + row_h, "CO₂ (ppm)", _fmt(co2, ""), metric_w - 4)
    _draw_metric(draw, metric_x + metric_w, top_y + row_h, "AQI", _fmt(aqi, ""), metric_w - 4)
