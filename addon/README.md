# ePaper Dashboard add-on

Renders an 800×480 1-bit dashboard image for the Seeed reTerminal E1001
ePaper display. The ESP32-S3 firmware fetches the image every 15 minutes.

## Install

Add this repository to Home Assistant and install via the add-on store —
see the [top-level README](../README.md#install-the-add-on) for the
one-click badge and step-by-step instructions.

For local development against a checkout of this repo, see
[Local development](#local-development) below.

## Endpoints

* `GET /` — HTML preview that auto-refreshes, with controls to simulate sensor values
* `GET /dashboard.png` — preview-friendly PNG
* `GET /dashboard.bmp` — 1-bit BMP for ESPHome `online_image`
* `GET /healthz` — health probe (also reports cache entry count)
* `POST /refresh` — clears the cache

All image endpoints accept optional sensor query parameters that the firmware
pushes on each wake. They appear in the "Indoors" widget:

* `indoor_temp` — °C (float)
* `indoor_hum` — % (float)
* `battery_pct` — % (0–100)

The Indoors widget also reads CO₂ in ppm from Home Assistant. The
`indoor_co2_entity` add-on option defaults to
`sensor.living_room_apollo_air_1_0ee7f0_co2`; set it to another entity ID if
needed. Missing or unavailable readings appear as a dash. CO₂ is refreshed
with the rendered image, subject to `refresh_cache_seconds`.

The `indoor_aqi_entity` option defaults to
`sensor.living_room_apollo_air_1_0ee7f0_nowcast_aqi` and can be changed to
another numeric AQI sensor. Unconfigured, unavailable, or non-numeric
readings appear as a dash.

The text beside AQI comes from `indoor_voc_quality_entity`, which defaults to
`sensor.living_room_apollo_air_1_0ee7f0_voc_quality`. The text is omitted
when the sensor is unavailable and shortened if it exceeds the available width.

Examples:

```
/dashboard.png?indoor_temp=21.3&indoor_hum=48&battery_pct=87   # normal
/dashboard.png?indoor_temp=21.3&indoor_hum=48&battery_pct=12   # low battery
/dashboard.png                                                 # cold boot
```

Responses include an `X-Cache: hit|miss` header. The cache keys on rounded
sensor values, so requests differing only in sub-degree noise reuse the
same rendered image.

## Local development

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8099
open http://localhost:8099/
```

Without a `SUPERVISOR_TOKEN` env var the weather and calendar widgets use
fallback fixture data.
