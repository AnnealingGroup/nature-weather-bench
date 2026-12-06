#!/usr/bin/env bash
set -euo pipefail

mkdir -p /workspace/output

python3 - <<'PY'
import json
import math
from pathlib import Path

pack = json.loads(Path("/workspace/data/pack.json").read_text(encoding="utf-8"))
pack_date = pack["pack_date"]
target_dates = pack["target_dates"]
stations = pack["stations"]
pairs = pack.get("l3_gradient_pairs", [])

MODELS = ("ecmwf_ifs025", "gfs_seamless", "icon_seamless")
WEIGHTS = {"ecmwf_ifs025": 0.45, "gfs_seamless": 0.30, "icon_seamless": 0.25}


def sigmoid(x: float) -> float:
    x = max(-20.0, min(20.0, x))
    return 1.0 / (1.0 + math.exp(-x))


l1_out = {}
l2_out = {}
l3_out = {}

for icao, sdata in stations.items():
    l1_out[icao] = {}
    l2_out[icao] = {}
    obs = sdata.get("track_a_observations", {})
    md = obs.get("metar_daily_past72h") or {}
    om_past = obs.get("open_meteo_past_daily") or {}

    # Estimate station-vs-grid Tmax/Tmin bias from recent overlapping METAR days
    tmax_biases, tmin_biases = [], []
    for d, m_row in md.items():
        if d in om_past and m_row.get("n_obs", 0) >= 6:
            if m_row.get("tmax_c") is not None and om_past[d].get("tmax_c") is not None:
                tmax_biases.append(float(m_row["tmax_c"]) - float(om_past[d]["tmax_c"]))
            if m_row.get("tmin_c") is not None and om_past[d].get("tmin_c") is not None:
                tmin_biases.append(float(m_row["tmin_c"]) - float(om_past[d]["tmin_c"]))
    tmax_bias = max(-2.5, min(2.5, sum(tmax_biases) / len(tmax_biases))) if tmax_biases else 0.0
    tmin_bias = max(-2.5, min(2.5, sum(tmin_biases) / len(tmin_biases))) if tmin_biases else 0.0

    prev_tmax = None
    if md:
        prev_tmax = md[sorted(md.keys())[-1]].get("tmax_c")
    if prev_tmax is None and om_past:
        prev_tmax = om_past[sorted(om_past.keys())[-1]].get("tmax_c")

    nwp = sdata.get("track_b_nwp_forecasts") or {}
    for td in target_dates:
        agg = {}
        for var in ("tmax_c", "tmin_c", "precip_mm", "max_wind_kt", "snowfall_cm"):
            num, den = 0.0, 0.0
            for m in MODELS:
                v = ((nwp.get(m) or {}).get(td) or {}).get(var)
                if v is not None:
                    w = WEIGHTS[m]
                    num += w * float(v)
                    den += w
            agg[var] = (num / den) if den > 0 else 0.0

        tmax_pred = round(agg["tmax_c"] + 0.35 * tmax_bias, 2)
        tmin_pred = round(min(tmax_pred - 0.5, agg["tmin_c"] + 0.35 * tmin_bias), 2)
        precip_pred = round(max(0.0, agg["precip_mm"]), 2)
        wind_pred = round(max(0.0, agg["max_wind_kt"]), 2)

        l1_out[icao][td] = {
            "tmax_c": tmax_pred,
            "tmin_c": tmin_pred,
            "precip_mm": precip_pred,
            "max_wind_kt": wind_pred,
        }

        snow_cm = agg["snowfall_cm"]
        if snow_cm >= 0.2:
            snow_p = sigmoid(1.8 * snow_cm - 0.1)
        elif precip_pred >= 0.5 and tmin_pred <= 1.0:
            snow_p = 0.30
        else:
            snow_p = 0.02

        rain_p = sigmoid(0.4 * (precip_pred - 10.0))
        if prev_tmax is not None:
            cold_p = sigmoid(0.65 * ((float(prev_tmax) - tmax_pred) - 6.0))
        else:
            cold_p = 0.03

        l2_out[icao][td] = {
            "snow_prob": round(max(0.01, min(0.99, snow_p)), 4),
            "heavy_rain_prob": round(max(0.01, min(0.99, rain_p)), 4),
            "cold_snap_prob": round(max(0.01, min(0.99, cold_p)), 4),
        }
        prev_tmax = tmax_pred

for pair in pairs:
    a, b = pair["station_a"], pair["station_b"]
    l3_out[pair["pair"]] = {
        td: {"delta_tmax_c": round(l1_out[a][td]["tmax_c"] - l1_out[b][td]["tmax_c"], 2)}
        for td in target_dates
    }

out = {
    "model": "oracle-bias-corrected-nwp-fusion",
    "category": "llm_agent",
    "pack_date": pack_date,
    "l1_station": l1_out,
    "l2_events": l2_out,
    "l3_gradients": l3_out,
}
Path("/workspace/output/predictions.json").write_text(
    json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)
print("Oracle forecast written to /workspace/output/predictions.json")
PY
