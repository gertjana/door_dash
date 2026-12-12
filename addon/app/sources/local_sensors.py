"""Local sensors source.

Temperature, humidity and battery values are pushed by the display on each
wake. Indoor CO₂, AQI and VOC quality are fetched from Home Assistant.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ..config import Settings
from ..ha_client import HAClient


def _sanitize(value: float | None) -> float | None:
    if value is None:
        return None
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return f


def _fetch_nonnegative(settings: Settings, entity_id: str) -> float | None:
    if not entity_id:
        return None
    state = HAClient(settings).get_state(entity_id)
    value = _sanitize(state.get("state")) if state else None
    return value if value is not None and value >= 0 else None


def fetch_co2(settings: Settings) -> float | None:
    """Fetch the configured indoor CO₂ sensor in ppm, if available."""
    return _fetch_nonnegative(settings, settings.indoor_co2_entity)


def fetch_aqi(settings: Settings) -> float | None:
    """Fetch the configured numeric air quality index, if available."""
    return _fetch_nonnegative(settings, settings.indoor_aqi_entity)


def fetch_voc_quality(settings: Settings) -> str | None:
    """Fetch the VOC quality state as text, omitting unavailable readings."""
    if not settings.indoor_voc_quality_entity:
        return None
    state = HAClient(settings).get_state(settings.indoor_voc_quality_entity)
    value = state.get("state") if state else None
    if not isinstance(value, str):
        return None
    value = " ".join(value.split())
    if value.lower() in {"", "unknown", "unavailable", "none"}:
        return None
    return value


@dataclass
class LocalSensors:
    indoor_temp: float | None = None  # °C
    indoor_hum: float | None = None  # %
    battery_pct: float | None = None  # 0-100

    @classmethod
    def from_query(
        cls,
        indoor_temp: float | None = None,
        indoor_hum: float | None = None,
        battery_pct: float | None = None,
    ) -> LocalSensors:
        t = _sanitize(indoor_temp)
        h = _sanitize(indoor_hum)
        b = _sanitize(battery_pct)
        if h is not None:
            h = max(0.0, min(100.0, h))
        if b is not None:
            b = max(0.0, min(100.0, b))
        return cls(indoor_temp=t, indoor_hum=h, battery_pct=b)

    def cache_key(self) -> tuple:
        """Quantize values for cache lookup (integer rounding per plan)."""
        return (
            round(self.indoor_temp) if self.indoor_temp is not None else None,
            round(self.indoor_hum) if self.indoor_hum is not None else None,
            round(self.battery_pct) if self.battery_pct is not None else None,
        )
