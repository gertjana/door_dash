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
) -> tuple[int, int, int, int]:
    """Render a labeled metric (label small on top, value big below)."""
    label_f = font(13)
    size = 22
    value_f = font(size, bold=True)
    while draw.textlength(value, font=value_f) > max_width and size > 10:
        size -= 1
        value_f = font(size, bold=True)
    draw_crisp_text(draw, (x, y), label, label_f)
    draw.text((x, y + 14), value, font=value_f, fill=0)
    return draw.textbbox((x, y + 14), value, font=value_f)


def render(
    sensors: LocalSensors,
    img: Image.Image,
    box: Box,
    co2: float | None = None,
    aqi: float | None = None,
    voc_quality: str | None = None,
) -> None:
    draw = ImageDraw.Draw(img)
    draw.text((box.x + 8, box.y + 4), "Indoors", font=font(20, bold=True), fill=0)

    # Centre two rows of metrics in the space below the title.
    bottom_pad = 8
    content_top = box.y + 32
    content_h = box.h - 32 - bottom_pad
    row_h = 45
    top_y = content_top + max(0, (content_h - row_h - 39) // 2)
    side_inset = 10
    metric_w = (box.w - 2 * side_inset) // 3
    metric_x = box.x + side_inset

    _draw_metric(draw, metric_x, top_y, "Temp", _fmt(sensors.indoor_temp, "°C"), metric_w - 4)
    _draw_metric(draw, metric_x + metric_w, top_y, "Hum.", _fmt(sensors.indoor_hum, "%"), metric_w - 4)
    _draw_metric(draw, metric_x + 2 * metric_w, top_y, "CO₂ (ppm)", _fmt(co2, ""), metric_w - 4)
    aqi_bbox = _draw_metric(
        draw, metric_x, top_y + row_h, "Air Quality Index", _fmt(aqi, ""), metric_w - 4
    )
    if voc_quality:
        quality_f = font(13)
        quality_text = voc_quality
        quality_x = aqi_bbox[2] + 8
        quality_width = box.x + box.w - side_inset - quality_x
        while quality_text and draw.textlength(quality_text, font=quality_f) > quality_width:
            quality_text = quality_text[:-1]
        if quality_text != voc_quality:
            while quality_text and draw.textlength(quality_text + "…", font=quality_f) > quality_width:
                quality_text = quality_text[:-1]
            quality_text += "…"
        quality_bbox = draw.textbbox((0, 0), quality_text, font=quality_f)
        quality_y = aqi_bbox[3] - quality_bbox[3]
        draw_crisp_text(draw, (quality_x, quality_y), quality_text, quality_f)
