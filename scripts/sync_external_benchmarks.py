#!/usr/bin/env python3
"""Sync comparable public weather benchmark models & cross-benchmark snapshots.

1. Open-Meteo Previous Runs API (`previous_day1`, issued on pack_date for T+1 UTC):
   Ingests 8 additional operational public AI & National Meteorological Agency models
   across the exact same 12 ICAO stations and UTC target window as `packs/2026-12-05/`:
     - ECMWF AIFS 0.25° (`ecmwf_aifs025_single`, AI — FINAL-Bench #1 agency model)
     - NOAA NCEP AIGFS 0.25° (`ncep_aigfs025`, AI — FINAL-Bench)
     - ECMWF IFS 9km HRES (`ecmwf_ifs`, Physics)
     - UK Met Office Unified Model (`ukmo_seamless`, Physics)
     - JMA GSM (`jma_seamless`, Physics — FINAL-Bench)
     - Météo-France ARPEGE/AROME (`meteofrance_seamless`, Physics)
     - China CMA GRAPES Global (`cma_grapes_global`, Physics)
     - Environment Canada GEM (`gem_seamless`, Physics — FINAL-Bench)
   Scores all submissions against the locked NOAA METAR + Open-Meteo ground truth
   and rebuilds `leaderboard/leaderboard.json` & `leaderboard/README.md`.

2. FINAL-Bench (`FINAL-Bench/Weather-Model-Leaderboard` on Hugging Face):
   Extracts the 5 directly overlapping cities (`Beijing/ZBAA`, `New York/KJFK`,
   `Chicago/KORD`, `Madrid/LEMD`, `Johannesburg/FAOR`) for `2026-12-06` (T+1 lead),
   records FINAL-Bench's published 2026 YTD 24-city T+1 RMSE reference table, and
   audits non-alignable public benchmarks (WeatherBench 2, Operational WeatherBench,
   Kalshi, Polymarket, Prophet Arena, ForecastBench).
"""

from __future__ import annotations

import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from nature_weather_bench.pack import _model_event_probs, rebuild_leaderboard
from nature_weather_bench.scoring import score_submission

USER_AGENT = "nature-weather-bench/0.2 (AnnealingGroup; +https://github.com/AnnealingGroup/nature-weather-bench)"

EXTERNAL_OM_MODELS: list[dict[str, str]] = [
    {
        "id": "ecmwf_aifs025_single",
        "name": "ECMWF AIFS 0.25° (AI)",
        "provider": "ECMWF",
        "model_type": "ai_weather",
        "benchmark_ref": "FINAL-Bench / Open-Meteo",
    },
    {
        "id": "ncep_aigfs025",
        "name": "NOAA AIGFS 0.25° (AI)",
        "provider": "NOAA NCEP",
        "model_type": "ai_weather",
        "benchmark_ref": "FINAL-Bench / Open-Meteo",
    },
    {
        "id": "ecmwf_ifs",
        "name": "ECMWF IFS 9km HRES",
        "provider": "ECMWF",
        "model_type": "nwp",
        "benchmark_ref": "Open-Meteo",
    },
    {
        "id": "ukmo_seamless",
        "name": "UKMO Unified Model",
        "provider": "UK Met Office",
        "model_type": "nwp",
        "benchmark_ref": "Open-Meteo",
    },
    {
        "id": "jma_seamless",
        "name": "JMA GSM Seamless",
        "provider": "JMA (Japan)",
        "model_type": "nwp",
        "benchmark_ref": "FINAL-Bench / Open-Meteo",
    },
    {
        "id": "meteofrance_seamless",
        "name": "Météo-France ARPEGE",
        "provider": "Météo-France",
        "model_type": "nwp",
        "benchmark_ref": "Open-Meteo",
    },
    {
        "id": "cma_grapes_global",
        "name": "CMA GRAPES Global",
        "provider": "CMA (China)",
        "model_type": "nwp",
        "benchmark_ref": "Open-Meteo",
    },
    {
        "id": "gem_seamless",
        "name": "ECCC GEM Seamless",
        "provider": "ECCC (Canada)",
        "model_type": "nwp",
        "benchmark_ref": "FINAL-Bench / Open-Meteo",
    },
]

FINAL_BENCH_OVERLAP: list[tuple[str, str]] = [
    ("Beijing", "ZBAA"),
    ("New York", "KJFK"),
    ("Chicago", "KORD"),
    ("Madrid", "LEMD"),
    ("Johannesburg", "FAOR"),
]

# Published 2026 YTD 1-day Tmax RMSE (°C) across 24 global cities vs ERA5
# Source: https://huggingface.co/spaces/FINAL-Bench/Weather-Model-Leaderboard (README.md, verified through 2026-11-10)
FINAL_BENCH_YTD_2026_REF: list[dict[str, Any]] = [
    {"rank": 1, "model": "Darwin-Prediction-Weather", "developer": "VIDRAFT", "type": "AI (Fusion)", "tmax_rmse_1d_c": 0.84, "tmin_rmse_1d_c": 0.91},
    {"rank": 2, "model": "ECMWF AIFS", "developer": "ECMWF", "type": "AI", "tmax_rmse_1d_c": 1.36, "tmin_rmse_1d_c": 1.52},
    {"rank": 3, "model": "ICON", "developer": "DWD", "type": "Physics", "tmax_rmse_1d_c": 1.44, "tmin_rmse_1d_c": None},
    {"rank": 4, "model": "ECMWF IFS", "developer": "ECMWF", "type": "Physics", "tmax_rmse_1d_c": 1.45, "tmin_rmse_1d_c": None},
    {"rank": 5, "model": "AIGFS", "developer": "NOAA NCEP", "type": "AI", "tmax_rmse_1d_c": 1.56, "tmin_rmse_1d_c": None},
    {"rank": 6, "model": "MET Nordic / IFS", "developer": "MET Norway", "type": "Physics", "tmax_rmse_1d_c": 1.61, "tmin_rmse_1d_c": None},
    {"rank": 7, "model": "GFS", "developer": "NOAA NCEP", "type": "Physics", "tmax_rmse_1d_c": 1.83, "tmin_rmse_1d_c": None},
    {"rank": 8, "model": "JMA GSM", "developer": "JMA", "type": "Physics", "tmax_rmse_1d_c": 1.92, "tmin_rmse_1d_c": None},
    {"rank": 9, "model": "GEM", "developer": "ECCC", "type": "Physics", "tmax_rmse_1d_c": 2.03, "tmin_rmse_1d_c": None},
]


def _http_get_json(url: str, timeout: int = 25, retries: int = 3) -> Any:
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_err = exc
            if attempt + 1 < retries:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def sync_open_meteo_previous_runs(pack_date: str = "2026-12-05", target_date: str = "2026-12-06") -> list[dict[str, Any]]:
    pack_path = REPO_ROOT / "packs" / pack_date / "pack.json"
    gt_path = REPO_ROOT / "settlements" / pack_date / "ground_truth.json"
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    gt = json.loads(gt_path.read_text(encoding="utf-8"))

    model_ids = [m["id"] for m in EXTERNAL_OM_MODELS]
    meta_by_id = {m["id"]: m for m in EXTERNAL_OM_MODELS}
    stations: dict[str, Any] = pack["stations"]

    per_model_l1: dict[str, dict[str, Any]] = {m: {} for m in model_ids}
    per_model_l2: dict[str, dict[str, Any]] = {m: {} for m in model_ids}

    for icao, sdata in stations.items():
        meta = sdata["meta"]
        params = urllib.parse.urlencode(
            {
                "latitude": f"{meta['lat']:.4f}",
                "longitude": f"{meta['lon']:.4f}",
                "hourly": "temperature_2m_previous_day1,precipitation_previous_day1,snowfall_previous_day1,wind_speed_10m_previous_day1",
                "wind_speed_unit": "kn",
                "models": ",".join(model_ids),
                "start_date": target_date,
                "end_date": target_date,
                "timezone": "UTC",
            }
        )
        url = f"https://previous-runs-api.open-meteo.com/v1/forecast?{params}"
        data = _http_get_json(url, timeout=25)
        h = data.get("hourly") or {}

        md = sdata["track_a_observations"].get("metar_daily_past72h") or {}
        prev_tmax: float | None = None
        if md:
            last_day = sorted(md.keys())[-1]
            if md[last_day].get("tmax_c") is not None:
                prev_tmax = float(md[last_day]["tmax_c"])

        for m in model_ids:
            ts = [float(v) for v in h.get(f"temperature_2m_previous_day1_{m}", []) if v is not None]
            ps = [float(v) for v in h.get(f"precipitation_previous_day1_{m}", []) if v is not None]
            ss = [float(v) for v in h.get(f"snowfall_previous_day1_{m}", []) if v is not None]
            ws = [float(v) for v in h.get(f"wind_speed_10m_previous_day1_{m}", []) if v is not None]
            fc = {
                "tmax_c": round(max(ts), 2) if ts else None,
                "tmin_c": round(min(ts), 2) if ts else None,
                "precip_mm": round(sum(ps), 2) if ps else None,
                "snowfall_cm": round(sum(ss), 2) if ss else 0.0,
                "max_wind_kt": round(max(ws), 2) if ws else None,
            }
            per_model_l1[m][icao] = {
                target_date: {
                    "tmax_c": fc["tmax_c"],
                    "tmin_c": fc["tmin_c"],
                    "precip_mm": fc["precip_mm"],
                    "max_wind_kt": fc["max_wind_kt"],
                }
            }
            per_model_l2[m][icao] = {target_date: _model_event_probs(fc, prev_tmax)}

    pairs = pack.get("l3_gradient_pairs", [])
    sub_dir = REPO_ROOT / "submissions" / pack_date
    sub_dir.mkdir(parents=True, exist_ok=True)

    for m in model_ids:
        l3: dict[str, Any] = {}
        for pair in pairs:
            a, b = pair["station_a"], pair["station_b"]
            ta = per_model_l1[m][a][target_date].get("tmax_c")
            tb = per_model_l1[m][b][target_date].get("tmax_c")
            if ta is not None and tb is not None:
                l3[pair["pair"]] = {target_date: {"delta_tmax_c": round(ta - tb, 2)}}

        sub = {
            "model": m,
            "category": "ai_weather" if meta_by_id[m]["model_type"] == "ai_weather" else "nwp_physics",
            "pack_date": pack_date,
            "external_source": {
                "api": "open-meteo-previous-runs-api (previous_day1)",
                "display_name": meta_by_id[m]["name"],
                "provider": meta_by_id[m]["provider"],
                "model_type": meta_by_id[m]["model_type"],
                "benchmark_ref": meta_by_id[m]["benchmark_ref"],
            },
            "l1_station": per_model_l1[m],
            "l2_events": per_model_l2[m],
            "l3_gradients": l3,
        }
        (sub_dir / f"{m}.json").write_text(json.dumps(sub, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Re-score ALL submissions against the locked immutable ground_truth.json
    scores: list[dict[str, Any]] = []
    for sf in sorted(sub_dir.glob("*.json")):
        pred = json.loads(sf.read_text(encoding="utf-8"))
        scores.append(score_submission(pred, gt))
    scores.sort(key=lambda s: s["composite_score"], reverse=True)

    scores_path = REPO_ROOT / "settlements" / pack_date / "scores.json"
    scores_path.write_text(json.dumps(scores, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rebuild_leaderboard(REPO_ROOT)
    return scores


def sync_final_bench_snapshot(pack_date: str = "2026-12-05", target_date: str = "2026-12-06") -> dict[str, Any]:
    urls = [
        "https://huggingface.co/spaces/FINAL-Bench/Weather-Model-Leaderboard/resolve/main/outlook.json",
        "https://hf-mirror.com/spaces/FINAL-Bench/Weather-Model-Leaderboard/resolve/main/outlook.json",
    ]
    outlook: dict[str, Any] | None = None
    used_url = ""
    for url in urls:
        try:
            outlook = _http_get_json(url, timeout=20, retries=2)
            used_url = url
            break
        except Exception:
            continue
    if outlook is None:
        raise RuntimeError("Could not fetch FINAL-Bench outlook.json from HF or hf-mirror")

    gt = json.loads((REPO_ROOT / "settlements" / pack_date / "ground_truth.json").read_text(encoding="utf-8"))
    cc_path = REPO_ROOT / "submissions" / pack_date / "claude-code-deepseek-agent.json"
    cc = json.loads(cc_path.read_text(encoding="utf-8"))

    fb_models = list(outlook["recent"]["F"].keys())
    city_rows: list[dict[str, Any]] = []

    for city, icao in FINAL_BENCH_OVERLAP:
        gt_tmax = gt["l1_station"][icao][target_date]["tmax_c"]
        cc_tmax = cc["l1_station"][icao][target_date]["tmax_c"]
        recent_dates = outlook["recent"]["cdates"][city]
        outlook_dates = outlook["cdates"][city]

        preds: dict[str, float | None] = {}
        source_bucket = ""
        fb_obs_val: float | None = None

        if target_date in recent_dates:
            idx = recent_dates.index(target_date)
            source_bucket = "recent (lead=1d, local calendar day)"
            fb_obs_val = outlook["recent"]["obs"][city][idx]
            for m in fb_models:
                preds[m] = outlook["recent"]["F"][m][city][0][idx]
        elif target_date in outlook_dates:
            idx = outlook_dates.index(target_date)
            source_bucket = f"outlook (day+{idx}, local calendar day; UTC- city)"
            for m in fb_models:
                preds[m] = outlook["models"][m][city][idx]
        else:
            source_bucket = "unavailable"

        city_rows.append(
            {
                "city": city,
                "icao": icao,
                "target_date": target_date,
                "nwb_metar_tmax_c": gt_tmax,
                "final_bench_obs_tmax_c": fb_obs_val,
                "claude_code_deepseek_agent_tmax_c": cc_tmax,
                "final_bench_source_bucket": source_bucket,
                "final_bench_model_tmax_c": preds,
            }
        )

    # Compute 5-city Tmax MAE/RMSE vs NWB METAR ground truth
    model_5city_metrics: list[dict[str, Any]] = []
    cc_errs = [r["claude_code_deepseek_agent_tmax_c"] - r["nwb_metar_tmax_c"] for r in city_rows]
    model_5city_metrics.append(
        {
            "model": "claude-code-deepseek-agent",
            "source": "Nature Weather Bench (UTC METAR)",
            "n_cities": len(cc_errs),
            "tmax_mae_c": round(sum(abs(e) for e in cc_errs) / len(cc_errs), 3),
            "tmax_rmse_c": round(math.sqrt(sum(e * e for e in cc_errs) / len(cc_errs)), 3),
        }
    )
    for m in fb_models:
        errs = []
        for r in city_rows:
            v = r["final_bench_model_tmax_c"].get(m)
            if v is not None:
                errs.append(float(v) - float(r["nwb_metar_tmax_c"]))
        if errs:
            model_5city_metrics.append(
                {
                    "model": m,
                    "source": "FINAL-Bench outlook.json (local day, city-center)",
                    "n_cities": len(errs),
                    "tmax_mae_c": round(sum(abs(e) for e in errs) / len(errs), 3),
                    "tmax_rmse_c": round(math.sqrt(sum(e * e for e in errs) / len(errs)), 3),
                }
            )
    model_5city_metrics.sort(key=lambda x: x["tmax_mae_c"])

    audit = {
        "synced_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pack_date": pack_date,
        "target_date": target_date,
        "aligned_sources": [
            {
                "name": "Open-Meteo Previous Runs API (Global AI & Agency NWP Suite)",
                "status": "fully_aligned_12_stations",
                "models_synced": [m["id"] for m in EXTERNAL_OM_MODELS],
                "alignment": "Exact same 12 ICAO airport coordinates, exact same 2026-12-06 UTC calendar day, T+1 (previous_day1) archived forecasts scored on all 85 L1/L2/L3 items against locked NOAA METAR + Open-Meteo ground truth.",
            },
            {
                "name": "FINAL-Bench Global Weather Model Leaderboard (Hugging Face)",
                "url": "https://huggingface.co/spaces/FINAL-Bench/Weather-Model-Leaderboard",
                "fetched_from": used_url,
                "issued_utc": outlook.get("issued"),
                "status": "partially_aligned_5_overlapping_cities",
                "overlapping_cities": [f"{c} ({icao})" for c, icao in FINAL_BENCH_OVERLAP],
                "alignment_notes": "Shares 5/12 cities (Beijing, New York, Chicago, Madrid, Johannesburg) and 2026-12-06 target date; differs in coordinate (city center vs ICAO airport), calendar boundary (local day vs UTC day), and primary truth (ERA5 reanalysis vs real-time NOAA METAR). Darwin-Prediction-Weather daily predictions are not exported in outlook.json, so its 2026 YTD 24-city 1-day RMSE is cited as reference.",
            },
        ],
        "non_alignable_benchmarks": [
            {
                "name": "WeatherBench 2 (Google Research)",
                "url": "https://sites.research.google/weatherbench/",
                "reason": "Offline historical gridded benchmark anchored on 2020 ERA5 reanalysis (0.25°/1.5° global grids); no live 2026-12-06 station-level point forecasts.",
            },
            {
                "name": "Operational WeatherBench (Brightband / WeatherBench-X)",
                "url": "https://www.brightband.com/",
                "reason": "Live daily gridded verification against ECMWF IFS operational analysis rather than public ICAO airport METAR point forecasts for our 12 stations.",
            },
            {
                "name": "Kalshi (KXHIGH*) & Polymarket Weather Markets",
                "reason": "Binary temperature-bucket contracts in °F settled via US NWS Daily Climate Reports (e.g., Central Park / Midway / Miami) in local time, covering only a handful of US cities (no China/Europe/Asia/Southern Hemisphere stations); public APIs are also network/geo-restricted from this host.",
            },
            {
                "name": "Prophet Arena & ForecastBench (FRI)",
                "url": "https://www.forecastbench.org/",
                "reason": "General-purpose LLM event forecasting leaderboards scored by Brier Score / simulated PnL on bi-weekly or Kalshi-derived binary questions; no daily continuous station-level Tmax/Tmin/precip/wind/snow outputs aligned to 2026-12-06.",
            },
        ],
        "final_bench_5city_2026_12_06": {
            "cities": city_rows,
            "summary_vs_nwb_metar": model_5city_metrics,
        },
        "final_bench_2026_ytd_reference": FINAL_BENCH_YTD_2026_REF,
    }

    ext_dir = REPO_ROOT / "external_benchmarks"
    ext_dir.mkdir(parents=True, exist_ok=True)
    (ext_dir / "public_benchmarks_sync.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return audit


def main() -> None:
    print("[1/2] Syncing 8 public AI & Agency NWP models from Open-Meteo Previous Runs API...")
    scores = sync_open_meteo_previous_runs()
    print(f"      Scored {len(scores)} total models on packs/2026-12-05 -> 2026-12-06:")
    for i, s in enumerate(scores, 1):
        print(
            f"      #{i:2d} {s['model']:30s} comp={s['composite_score']:.4f} "
            f"tmax={s['l1']['tmax_c']['mae']:.3f} tmin={s['l1']['tmin_c']['mae']:.3f} "
            f"brier={s['l2']['brier_overall']:.4f} l3={s['l3']['delta_tmax_mae']:.2f}"
        )

    print("[2/2] Syncing FINAL-Bench 5-city overlapping snapshot & external benchmark audit...")
    audit = sync_final_bench_snapshot()
    print("      5-city overlap vs NWB METAR (Tmax MAE):")
    for row in audit["final_bench_5city_2026_12_06"]["summary_vs_nwb_metar"]:
        print(f"      - {row['model']:30s} MAE={row['tmax_mae_c']:.3f}°C RMSE={row['tmax_rmse_c']:.3f}°C ({row['source']})")


if __name__ == "__main__":
    main()
