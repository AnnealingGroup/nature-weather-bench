"""Daily pack generator, NWP baseline runner, Nature-as-Verifier settler, and leaderboard builder."""

from __future__ import annotations

import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .fetcher import (
    NWP_MODELS,
    fetch_metar_history,
    fetch_open_meteo_station,
    summarize_metar_daily,
)
from .scoring import score_submission
from .stations import GRADIENT_PAIRS, STATION_BY_ICAO, Station, sample_stations_for_date


def _sigmoid(x: float) -> float:
    x = max(-20.0, min(20.0, x))
    return 1.0 / (1.0 + math.exp(-x))


def _model_event_probs(
    day_fc: dict[str, float | None],
    prev_tmax: float | None,
) -> dict[str, float]:
    """Convert deterministic NWP daily outputs into calibrated event probabilities."""
    snow_cm = float(day_fc.get("snowfall_cm") or 0.0)
    precip_mm = float(day_fc.get("precip_mm") or 0.0)
    tmax = day_fc.get("tmax_c")
    tmin = day_fc.get("tmin_c")

    # Snow event: snowfall >= 0.1 cm OR (precip >= 0.5mm and tmin <= 1.0 C)
    if snow_cm > 0.0:
        snow_p = _sigmoid(1.5 * snow_cm - 0.2)
    elif precip_mm >= 0.5 and tmin is not None and tmin <= 1.0:
        snow_p = 0.35
    else:
        snow_p = 0.03

    # Heavy rain event: precip >= 10 mm
    rain_p = _sigmoid(0.35 * (precip_mm - 10.0))

    # Cold snap event: tmax drops >= 6.0 C relative to previous day
    if tmax is not None and prev_tmax is not None:
        drop = prev_tmax - tmax
        cold_p = _sigmoid(0.6 * (drop - 6.0))
    else:
        cold_p = 0.05

    return {
        "snow_prob": round(max(0.01, min(0.99, snow_p)), 4),
        "heavy_rain_prob": round(max(0.01, min(0.99, rain_p)), 4),
        "cold_snap_prob": round(max(0.01, min(0.99, cold_p)), 4),
    }


def generate_daily_pack(
    pack_date_str: str,
    out_root: Path,
    n_china: int = 4,
    n_global: int = 8,
    horizons: tuple[int, ...] = (1, 3, 7),
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Generate a timestamp-locked daily benchmark pack & deterministic NWP baselines."""
    pack_dt = date.fromisoformat(pack_date_str)
    target_dates = [(pack_dt + timedelta(days=h)).isoformat() for h in horizons]
    past_dates = [(pack_dt - timedelta(days=d)).isoformat() for d in (3, 2, 1)]

    stations = sample_stations_for_date(pack_date_str, n_china=n_china, n_global=n_global)
    icaos = [s.icao for s in stations]

    metars = fetch_metar_history(icaos, hours=72)
    nwp_data: dict[str, dict[str, Any]] = {}
    for st in stations:
        try:
            nwp_data[st.icao] = fetch_open_meteo_station(
                st,
                forecast_days=max(horizons) + 2,
                past_days=4,
            )
        except Exception as exc:
            nwp_data[st.icao] = {"error": str(exc), "dates": [], "models": {}}

    active_pairs = [
        {"pair": f"{a}-{b}", "station_a": a, "station_b": b, "description": desc}
        for a, b, desc in GRADIENT_PAIRS
        if a in icaos and b in icaos
    ]
    if not active_pairs and len(icaos) >= 2:
        active_pairs.append(
            {
                "pair": f"{icaos[0]}-{icaos[1]}",
                "station_a": icaos[0],
                "station_b": icaos[1],
                "description": f"{stations[0].name} vs {stations[1].name} thermal gradient",
            }
        )

    station_entries: dict[str, Any] = {}
    for st in stations:
        metar_daily = summarize_metar_daily(metars.get(st.icao, []))
        # Filter past observations strictly <= pack_date (anti-leakage!)
        past_metar_daily = {d: v for d, v in metar_daily.items() if d <= pack_date_str}
        # Open-Meteo past actuals strictly < pack_date
        om_models = nwp_data.get(st.icao, {}).get("models", {})
        past_obs_om: dict[str, Any] = {}
        ref_model = om_models.get("ecmwf_ifs025") or next(iter(om_models.values()), {})
        for pd in past_dates:
            if pd in ref_model:
                past_obs_om[pd] = ref_model[pd]

        # Forecasts for target dates per NWP model
        forecasts_by_model: dict[str, dict[str, Any]] = {}
        for m in NWP_MODELS:
            m_days = om_models.get(m, {})
            forecasts_by_model[m] = {td: m_days.get(td) for td in target_dates if td in m_days}

        station_entries[st.icao] = {
            "meta": st.to_dict(),
            "track_a_observations": {
                "metar_daily_past72h": past_metar_daily,
                "recent_metar_raw": [
                    m for m in metars.get(st.icao, []) if (m.get("time_utc") or "")[:10] <= pack_date_str
                ][-12:],
                "open_meteo_past_daily": past_obs_om,
            },
            "track_b_nwp_forecasts": forecasts_by_model,
        }

    pack: dict[str, Any] = {
        "schema_version": "1.0",
        "pack_date": pack_date_str,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "horizons_days": list(horizons),
        "target_dates": target_dates,
        "stations": station_entries,
        "l3_gradient_pairs": active_pairs,
    }

    # Build JSONL question list
    questions: list[dict[str, Any]] = []
    for icao in icaos:
        for h, td in zip(horizons, target_dates):
            questions.append(
                {
                    "qid": f"{pack_date_str}:{icao}:T+{h}:L1",
                    "level": "L1",
                    "icao": icao,
                    "horizon_days": h,
                    "target_date": td,
                    "targets": ["tmax_c", "tmin_c", "precip_mm", "max_wind_kt"],
                }
            )
            questions.append(
                {
                    "qid": f"{pack_date_str}:{icao}:T+{h}:L2",
                    "level": "L2",
                    "icao": icao,
                    "horizon_days": h,
                    "target_date": td,
                    "targets": ["snow_prob", "heavy_rain_prob", "cold_snap_prob"],
                }
            )
    for pair in active_pairs:
        for h, td in zip(horizons, target_dates):
            questions.append(
                {
                    "qid": f"{pack_date_str}:{pair['pair']}:T+{h}:L3",
                    "level": "L3",
                    "pair": pair["pair"],
                    "horizon_days": h,
                    "target_date": td,
                    "targets": ["delta_tmax_c"],
                }
            )

    pack_dir = out_root / "packs" / pack_date_str
    pack_dir.mkdir(parents=True, exist_ok=True)
    (pack_dir / "pack.json").write_text(json.dumps(pack, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (pack_dir / "questions.jsonl").open("w", encoding="utf-8") as fh:
        for q in questions:
            fh.write(json.dumps(q, ensure_ascii=False) + "\n")

    # Generate & save deterministic baseline predictions
    baselines = build_deterministic_baselines(pack)
    sub_dir = out_root / "submissions" / pack_date_str
    sub_dir.mkdir(parents=True, exist_ok=True)
    for b in baselines:
        slug = b["model"].lower().replace(" ", "_")
        (sub_dir / f"{slug}.json").write_text(json.dumps(b, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return pack, baselines


def build_deterministic_baselines(pack: dict[str, Any]) -> list[dict[str, Any]]:
    """Produce baseline predictions for ECMWF IFS, GFS, ICON, Ensemble Mean, and Persistence."""
    pack_date = pack["pack_date"]
    target_dates: list[str] = pack["target_dates"]
    stations: dict[str, Any] = pack["stations"]
    pairs: list[dict[str, Any]] = pack.get("l3_gradient_pairs", [])

    def _get_prev_tmax(icao: str) -> float | None:
        obs = stations[icao]["track_a_observations"]
        md = obs.get("metar_daily_past72h") or {}
        if md:
            last_day = sorted(md.keys())[-1]
            if md[last_day].get("tmax_c") is not None:
                return float(md[last_day]["tmax_c"])
        om = obs.get("open_meteo_past_daily") or {}
        if om:
            last_day = sorted(om.keys())[-1]
            if om[last_day].get("tmax_c") is not None:
                return float(om[last_day]["tmax_c"])
        return None

    def _get_last_obs(icao: str) -> dict[str, float]:
        obs = stations[icao]["track_a_observations"]
        om = obs.get("open_meteo_past_daily") or {}
        md = obs.get("metar_daily_past72h") or {}
        last_om = om[sorted(om.keys())[-1]] if om else {}
        last_md = md[sorted(md.keys())[-1]] if md else {}
        return {
            "tmax_c": float(last_md.get("tmax_c") if last_md.get("tmax_c") is not None else (last_om.get("tmax_c") or 10.0)),
            "tmin_c": float(last_md.get("tmin_c") if last_md.get("tmin_c") is not None else (last_om.get("tmin_c") or 2.0)),
            "precip_mm": float(last_om.get("precip_mm") or 0.0),
            "max_wind_kt": float(last_md.get("max_wind_kt") if last_md.get("max_wind_kt") is not None else (last_om.get("max_wind_kt") or 10.0)),
            "snow_observed": bool(last_md.get("snow_observed", False)),
        }

    results: list[dict[str, Any]] = []

    # 1. Persistence reference baseline (sanity floor)
    pers: dict[str, Any] = {
        "model": "persistence",
        "category": "reference_baseline",
        "pack_date": pack_date,
        "l1_station": {},
        "l2_events": {},
        "l3_gradients": {},
    }
    for icao in stations:
        last = _get_last_obs(icao)
        pers["l1_station"][icao] = {
            td: {
                "tmax_c": round(last["tmax_c"], 2),
                "tmin_c": round(last["tmin_c"], 2),
                "precip_mm": round(last["precip_mm"], 2),
                "max_wind_kt": round(last["max_wind_kt"], 2),
            }
            for td in target_dates
        }
        pers["l2_events"][icao] = {
            td: {
                "snow_prob": 0.65 if last["snow_observed"] else 0.05,
                "heavy_rain_prob": 0.50 if last["precip_mm"] >= 10.0 else 0.05,
                "cold_snap_prob": 0.05,
            }
            for td in target_dates
        }
    for pair in pairs:
        a, b = pair["station_a"], pair["station_b"]
        pers["l3_gradients"][pair["pair"]] = {
            td: {
                "delta_tmax_c": round(
                    pers["l1_station"][a][td]["tmax_c"] - pers["l1_station"][b][td]["tmax_c"], 2
                )
            }
            for td in target_dates
        }
    results.append(pers)

    # 2. Individual NWP models
    for model_name in NWP_MODELS:
        sub: dict[str, Any] = {
            "model": model_name,
            "category": "nwp_physics",
            "pack_date": pack_date,
            "l1_station": {},
            "l2_events": {},
            "l3_gradients": {},
        }
        for icao, sdata in stations.items():
            prev_tmax = _get_prev_tmax(icao)
            m_fc = (sdata.get("track_b_nwp_forecasts") or {}).get(model_name) or {}
            sub["l1_station"][icao] = {}
            sub["l2_events"][icao] = {}
            for td in target_dates:
                fc = m_fc.get(td) or {}
                sub["l1_station"][icao][td] = {
                    "tmax_c": fc.get("tmax_c"),
                    "tmin_c": fc.get("tmin_c"),
                    "precip_mm": fc.get("precip_mm"),
                    "max_wind_kt": fc.get("max_wind_kt"),
                }
                sub["l2_events"][icao][td] = _model_event_probs(fc, prev_tmax)
                if fc.get("tmax_c") is not None:
                    prev_tmax = float(fc["tmax_c"])
        for pair in pairs:
            a, b = pair["station_a"], pair["station_b"]
            sub["l3_gradients"][pair["pair"]] = {}
            for td in target_dates:
                ta = sub["l1_station"][a][td].get("tmax_c")
                tb = sub["l1_station"][b][td].get("tmax_c")
                if ta is not None and tb is not None:
                    sub["l3_gradients"][pair["pair"]][td] = {"delta_tmax_c": round(ta - tb, 2)}
        results.append(sub)

    # 3. Multi-Model Equal-Weight Ensemble Mean
    ens: dict[str, Any] = {
        "model": "ensemble_mean",
        "category": "nwp_ensemble",
        "pack_date": pack_date,
        "l1_station": {},
        "l2_events": {},
        "l3_gradients": {},
    }
    nwp_subs = [r for r in results if r["model"] in NWP_MODELS]
    for icao in stations:
        ens["l1_station"][icao] = {}
        ens["l2_events"][icao] = {}
        for td in target_dates:
            l1_agg: dict[str, float | None] = {}
            for var in ("tmax_c", "tmin_c", "precip_mm", "max_wind_kt"):
                vals = [
                    r["l1_station"][icao][td][var]
                    for r in nwp_subs
                    if r["l1_station"][icao][td].get(var) is not None
                ]
                l1_agg[var] = round(sum(vals) / len(vals), 2) if vals else None
            ens["l1_station"][icao][td] = l1_agg

            l2_agg: dict[str, float] = {}
            for ev in ("snow_prob", "heavy_rain_prob", "cold_snap_prob"):
                vals = [r["l2_events"][icao][td][ev] for r in nwp_subs]
                l2_agg[ev] = round(sum(vals) / len(vals), 4) if vals else 0.05
            ens["l2_events"][icao][td] = l2_agg

    for pair in pairs:
        a, b = pair["station_a"], pair["station_b"]
        ens["l3_gradients"][pair["pair"]] = {}
        for td in target_dates:
            ta = ens["l1_station"][a][td].get("tmax_c")
            tb = ens["l1_station"][b][td].get("tmax_c")
            if ta is not None and tb is not None:
                ens["l3_gradients"][pair["pair"]][td] = {"delta_tmax_c": round(ta - tb, 2)}
    results.append(ens)

    return results


def settle_pack(
    pack_path: Path,
    out_root: Path,
    as_of_date: str | None = None,
) -> dict[str, Any] | None:
    """Nature-as-Verifier settlement: fetch real NOAA METAR + Open-Meteo actuals for matured dates."""
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    pack_date = pack["pack_date"]
    today_utc = as_of_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    matured_dates = [td for td in pack["target_dates"] if td <= today_utc]
    if not matured_dates:
        return None

    icaos = list(pack["stations"].keys())
    metars = fetch_metar_history(icaos, hours=72)

    gt_l1: dict[str, dict[str, Any]] = {}
    gt_l2: dict[str, dict[str, Any]] = {}
    gt_l3: dict[str, dict[str, Any]] = {}

    for icao, sdata in pack["stations"].items():
        st = STATION_BY_ICAO.get(icao) or Station(**sdata["meta"])
        metar_daily = summarize_metar_daily(metars.get(icao, []))
        try:
            om = fetch_open_meteo_station(st, forecast_days=2, past_days=10, models=("ecmwf_ifs025",))
            om_daily = om["models"].get("ecmwf_ifs025", {})
        except Exception:
            om_daily = {}

        gt_l1[icao] = {}
        gt_l2[icao] = {}
        for td in matured_dates:
            md = metar_daily.get(td, {})
            od = om_daily.get(td, {})
            # Prefer real METAR for station extrema & wxString; supplement precip/missing with Open-Meteo actuals
            tmax = md.get("tmax_c") if md.get("n_obs", 0) >= 6 and md.get("tmax_c") is not None else od.get("tmax_c")
            tmin = md.get("tmin_c") if md.get("n_obs", 0) >= 6 and md.get("tmin_c") is not None else od.get("tmin_c")
            wind = md.get("max_wind_kt") if md.get("n_obs", 0) >= 6 and md.get("max_wind_kt") is not None else od.get("max_wind_kt")
            precip = od.get("precip_mm")

            prev_d = (date.fromisoformat(td) - timedelta(days=1)).isoformat()
            prev_tmax = (metar_daily.get(prev_d) or {}).get("tmax_c") or (om_daily.get(prev_d) or {}).get("tmax_c")

            snow_bool = bool(md.get("snow_observed", False)) or float(od.get("snowfall_cm") or 0.0) >= 0.2
            heavy_rain_bool = float(precip or 0.0) >= 10.0
            cold_snap_bool = (
                (prev_tmax is not None and tmax is not None and (prev_tmax - tmax) >= 6.0)
            )

            gt_l1[icao][td] = {
                "tmax_c": tmax,
                "tmin_c": tmin,
                "precip_mm": precip,
                "max_wind_kt": wind,
                "source": "noaa_metar+open_meteo" if md.get("n_obs", 0) >= 6 else "open_meteo_actuals",
                "metar_n_obs": md.get("n_obs", 0),
                "metar_wx": md.get("sample_wx", []),
            }
            gt_l2[icao][td] = {
                "snow": snow_bool,
                "heavy_rain": heavy_rain_bool,
                "cold_snap": cold_snap_bool,
            }

    for pair in pack.get("l3_gradient_pairs", []):
        a, b = pair["station_a"], pair["station_b"]
        gt_l3[pair["pair"]] = {}
        for td in matured_dates:
            ta = (gt_l1.get(a) or {}).get(td, {}).get("tmax_c")
            tb = (gt_l1.get(b) or {}).get(td, {}).get("tmax_c")
            if ta is not None and tb is not None:
                gt_l3[pair["pair"]][td] = {"delta_tmax_c": round(ta - tb, 2)}

    ground_truth = {
        "pack_date": pack_date,
        "settled_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "matured_dates": matured_dates,
        "l1_station": gt_l1,
        "l2_events": gt_l2,
        "l3_gradients": gt_l3,
    }

    gt_dir = out_root / "settlements" / pack_date
    gt_dir.mkdir(parents=True, exist_ok=True)
    (gt_dir / "ground_truth.json").write_text(
        json.dumps(ground_truth, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # Score all submissions for this pack_date
    sub_dir = out_root / "submissions" / pack_date
    scores: list[dict[str, Any]] = []
    if sub_dir.is_dir():
        for sf in sorted(sub_dir.glob("*.json")):
            pred = json.loads(sf.read_text(encoding="utf-8"))
            scores.append(score_submission(pred, ground_truth))
    scores.sort(key=lambda s: s["composite_score"], reverse=True)
    (gt_dir / "scores.json").write_text(json.dumps(scores, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    rebuild_leaderboard(out_root)
    return {"ground_truth": ground_truth, "scores": scores}


def rebuild_leaderboard(out_root: Path) -> None:
    """Aggregate all settled pack scores into leaderboard/leaderboard.json & leaderboard/README.md."""
    settlements_dir = out_root / "settlements"
    all_runs: list[dict[str, Any]] = []
    if settlements_dir.is_dir():
        for sc_file in sorted(settlements_dir.glob("*/scores.json")):
            rows = json.loads(sc_file.read_text(encoding="utf-8"))
            all_runs.extend(rows)

    # Aggregate per model (unified task leaderboard)
    by_model: dict[str, list[dict[str, Any]]] = {}
    for r in all_runs:
        by_model.setdefault(r["model"], []).append(r)

    summary: list[dict[str, Any]] = []
    for model, rows in by_model.items():
        def _avg(vals: list[float | None]) -> float | None:
            clean = [v for v in vals if v is not None]
            return round(sum(clean) / len(clean), 4) if clean else None

        category = next((r.get("category") for r in rows if r.get("category")), "nwp_physics")
        telemetries = [r["agent_telemetry"] for r in rows if isinstance(r.get("agent_telemetry"), dict)]
        tools_summary = "-"
        if telemetries:
            latest_t = telemetries[-1]
            by_name = latest_t.get("tool_calls_by_name") or {}
            total_calls = latest_t.get("tool_calls_total", 0)
            if by_name:
                parts = [f"{k}:{v}" for k, v in sorted(by_name.items())]
                tools_summary = f"{total_calls} calls ({', '.join(parts)})"
            else:
                tools_summary = f"{total_calls} calls"

        entry: dict[str, Any] = {
            "model": model,
            "category": category,
            "packs_evaluated": len(rows),
            "composite_score": _avg([r["composite_score"] for r in rows]),
            "tmax_mae_c": _avg([r["l1"]["tmax_c"]["mae"] for r in rows]),
            "tmin_mae_c": _avg([r["l1"]["tmin_c"]["mae"] for r in rows]),
            "precip_mae_mm": _avg([r["l1"]["precip_mm"]["mae"] for r in rows]),
            "wind_mae_kt": _avg([r["l1"]["max_wind_kt"]["mae"] for r in rows]),
            "l2_brier": _avg([r["l2"]["brier_overall"] for r in rows]),
            "l3_grad_mae_c": _avg([r["l3"]["delta_tmax_mae"] for r in rows]),
            "tools_summary": tools_summary,
        }
        if telemetries:
            entry["agent_telemetry"] = telemetries[-1]
        summary.append(entry)
    summary.sort(key=lambda x: x["composite_score"] or 0.0, reverse=True)

    lb_dir = out_root / "leaderboard"
    lb_dir.mkdir(parents=True, exist_ok=True)
    (lb_dir / "leaderboard.json").write_text(
        json.dumps(
            {
                "updated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "task": "unified_multi_granularity_forecast",
                "standings": summary,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Nature Weather Bench Leaderboard",
        "",
        f"Updated (UTC): `{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}`",
        "",
        "Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.",
        "",
        "| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |",
        "| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for rank, row in enumerate(summary, start=1):
        fmt = lambda v: f"{v:.3f}" if isinstance(v, (int, float)) else "-"
        lines.append(
            f"| {rank} | `{row['model']}` | `{row['category']}` | {row.get('tools_summary', '-')} | {row['packs_evaluated']} | "
            f"**{fmt(row['composite_score'])}** | {fmt(row['tmax_mae_c'])} | {fmt(row['tmin_mae_c'])} | "
            f"{fmt(row['precip_mae_mm'])} | {fmt(row['l2_brier'])} | {fmt(row['l3_grad_mae_c'])} |"
        )
    lines.append("")
    (lb_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")
