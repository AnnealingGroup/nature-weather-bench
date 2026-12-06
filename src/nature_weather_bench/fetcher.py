"""Live meteorological data fetcher (stdlib-only, zero external dependencies).

Sources:
  1. NOAA Aviation Weather Center METAR API (aviationweather.gov) — real-time
     and past-72h airport/station observations including wxString (SN, RA, TS...).
  2. Open-Meteo Multi-Model Forecast & Past-Days API (api.open-meteo.com) —
     ECMWF IFS (`ecmwf_ifs025`), NOAA GFS (`gfs_seamless`), DWD ICON
     (`icon_seamless`), plus historical actuals for cross-checking T+7.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from .stations import Station

USER_AGENT = "nature-weather-bench/0.1 (AnnealingGroup; +https://github.com/AnnealingGroup/nature-weather-bench)"
NWP_MODELS = ("ecmwf_ifs025", "gfs_seamless", "icon_seamless")

SNOW_TOKENS = ("SN", "SG", "GS", "BLSN", "DRSN", "SHSN")
RAIN_TOKENS = ("RA", "DZ", "SHRA", "TSRA")


def _http_get_json(url: str, timeout: int = 20, retries: int = 3) -> Any:
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw.strip() else []
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_err = exc
            if attempt + 1 < retries:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"HTTP fetch failed after {retries} attempts for {url}: {last_err}")


def fetch_metar_history(icaos: list[str], hours: int = 72) -> dict[str, list[dict[str, Any]]]:
    """Fetch METAR observations for the given ICAO stations over the past `hours`."""
    grouped: dict[str, list[dict[str, Any]]] = {icao: [] for icao in icaos}
    if not icaos:
        return grouped

    # Query in batches of 15 to keep URLs short and reliable
    for idx in range(0, len(icaos), 15):
        batch = icaos[idx : idx + 15]
        params = urllib.parse.urlencode({"ids": ",".join(batch), "format": "json", "hours": str(hours)})
        url = f"https://aviationweather.gov/api/data/metar?{params}"
        try:
            rows = _http_get_json(url, timeout=25)
        except Exception:
            rows = []
        if not isinstance(rows, list):
            continue
        for row in rows:
            icao = row.get("icaoId")
            if icao in grouped:
                obs_time = row.get("obsTime")
                iso_time = (
                    datetime.fromtimestamp(int(obs_time), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                    if obs_time is not None
                    else row.get("reportTime")
                )
                wx = str(row.get("wxString") or "")
                raw_ob = str(row.get("rawOb") or "")
                grouped[icao].append(
                    {
                        "time_utc": iso_time,
                        "temp_c": row.get("temp"),
                        "dewp_c": row.get("dewp"),
                        "wspd_kt": row.get("wspd"),
                        "wdir_deg": row.get("wdir"),
                        "slp_hpa": row.get("slp"),
                        "visib": row.get("visib"),
                        "wx": wx,
                        "raw": raw_ob,
                    }
                )
    for icao in grouped:
        grouped[icao].sort(key=lambda r: r.get("time_utc") or "")
    return grouped


def summarize_metar_daily(metars: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Aggregate raw METAR reports by UTC date (YYYY-MM-DD)."""
    by_day: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for m in metars:
        t = m.get("time_utc")
        if t and len(t) >= 10:
            by_day[t[:10]].append(m)

    summary: dict[str, dict[str, Any]] = {}
    for day, rows in sorted(by_day.items()):
        temps = [float(r["temp_c"]) for r in rows if r.get("temp_c") is not None]
        winds = [float(r["wspd_kt"]) for r in rows if r.get("wspd_kt") is not None]
        # Only inspect NOAA's structured wxString field (never rawOb, where ICAO codes like ZGSZ contain "GS")
        wx_tokens = [tok for r in rows for tok in (r.get("wx") or "").split() if tok]
        has_snow = any(any(st in tok for st in SNOW_TOKENS) for tok in wx_tokens)
        has_rain = any(any(rt in tok for rt in RAIN_TOKENS) for tok in wx_tokens)
        summary[day] = {
            "n_obs": len(rows),
            "tmax_c": round(max(temps), 2) if temps else None,
            "tmin_c": round(min(temps), 2) if temps else None,
            "max_wind_kt": round(max(winds), 2) if winds else None,
            "snow_observed": has_snow,
            "rain_observed": has_rain,
            "sample_wx": sorted({r["wx"] for r in rows if r.get("wx")})[:8],
        }
    return summary


def fetch_open_meteo_station(
    station: Station,
    forecast_days: int = 8,
    past_days: int = 3,
    models: tuple[str, ...] = NWP_MODELS,
) -> dict[str, Any]:
    """Fetch daily multi-model NWP forecasts + past-day actuals from Open-Meteo."""
    params = urllib.parse.urlencode(
        {
            "latitude": f"{station.lat:.4f}",
            "longitude": f"{station.lon:.4f}",
            "daily": ",".join(
                [
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_sum",
                    "snowfall_sum",
                    "wind_speed_10m_max",
                ]
            ),
            "wind_speed_unit": "kn",
            "timezone": "UTC",
            "forecast_days": str(forecast_days),
            "past_days": str(past_days),
            "models": ",".join(models),
        }
    )
    url = f"https://api.open-meteo.com/v1/forecast?{params}"
    data = _http_get_json(url, timeout=25)
    daily = data.get("daily") or {}
    dates: list[str] = daily.get("time") or []

    per_model: dict[str, dict[str, dict[str, float | None]]] = {}
    for model in models:
        m_map: dict[str, dict[str, float | None]] = {}
        tmax_arr = daily.get(f"temperature_2m_max_{model}") or daily.get("temperature_2m_max") or []
        tmin_arr = daily.get(f"temperature_2m_min_{model}") or daily.get("temperature_2m_min") or []
        prec_arr = daily.get(f"precipitation_sum_{model}") or daily.get("precipitation_sum") or []
        snow_arr = daily.get(f"snowfall_sum_{model}") or daily.get("snowfall_sum") or []
        wind_arr = daily.get(f"wind_speed_10m_max_{model}") or daily.get("wind_speed_10m_max") or []
        for i, d in enumerate(dates):
            m_map[d] = {
                "tmax_c": tmax_arr[i] if i < len(tmax_arr) else None,
                "tmin_c": tmin_arr[i] if i < len(tmin_arr) else None,
                "precip_mm": prec_arr[i] if i < len(prec_arr) else None,
                "snowfall_cm": snow_arr[i] if i < len(snow_arr) else None,
                "max_wind_kt": wind_arr[i] if i < len(wind_arr) else None,
            }
        per_model[model] = m_map

    return {
        "dates": dates,
        "models": per_model,
    }
