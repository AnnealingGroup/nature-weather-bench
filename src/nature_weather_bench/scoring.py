"""Scoring engine for Nature Weather Bench (L1 Point, L2 Extreme Event, L3 Regional Gradient)."""

from __future__ import annotations

import math
from typing import Any


def _safe_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        f = float(val)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def _clip01(val: float) -> float:
    return max(0.0, min(1.0, val))


def score_submission(
    prediction: dict[str, Any],
    ground_truth: dict[str, Any],
) -> dict[str, Any]:
    """Score a prediction dict against ground truth across L1, L2, and L3 tasks.

    Expected prediction schema:
      {
        "model": "...",
        "category": "llm_agent" | "ai_weather" | "nwp_ensemble" | "nwp_physics" | "reference_baseline",
        "pack_date": "YYYY-MM-DD",
        "l1_station": {
          "<ICAO>": {
            "<YYYY-MM-DD>": {
              "tmax_c": float, "tmin_c": float, "precip_mm": float, "max_wind_kt": float
            }
          }
        },
        "l2_events": {
          "<ICAO>": {
            "<YYYY-MM-DD>": {
              "snow_prob": float, "heavy_rain_prob": float, "cold_snap_prob": float
            }
          }
        },
        "l3_gradients": {
          "<ICAO_A>-<ICAO_B>": {
            "<YYYY-MM-DD>": {"delta_tmax_c": float}
          }
        }
      }
    """
    l1_errors: dict[str, list[float]] = {
        "tmax_c": [],
        "tmin_c": [],
        "precip_mm": [],
        "max_wind_kt": [],
    }
    l2_brier_by_event: dict[str, list[float]] = {
        "snow_prob": [],
        "heavy_rain_prob": [],
        "cold_snap_prob": [],
    }
    l3_errors: list[float] = []

    missing_l1 = 0
    total_l1 = 0

    gt_l1 = ground_truth.get("l1_station", {})
    pred_l1 = prediction.get("l1_station", {})
    for icao, dates in gt_l1.items():
        for d, truth_vals in dates.items():
            p_vals = (pred_l1.get(icao) or {}).get(d) or {}
            for var in l1_errors:
                t_val = _safe_float(truth_vals.get(var))
                if t_val is None:
                    continue
                total_l1 += 1
                p_val = _safe_float(p_vals.get(var))
                if p_val is None:
                    missing_l1 += 1
                    continue
                l1_errors[var].append(p_val - t_val)

    gt_l2 = ground_truth.get("l2_events", {})
    pred_l2 = prediction.get("l2_events", {})
    missing_l2 = 0
    total_l2 = 0
    for icao, dates in gt_l2.items():
        for d, truth_vals in dates.items():
            p_vals = (pred_l2.get(icao) or {}).get(d) or {}
            for key, truth_key in (
                ("snow_prob", "snow"),
                ("heavy_rain_prob", "heavy_rain"),
                ("cold_snap_prob", "cold_snap"),
            ):
                t_raw = truth_vals.get(truth_key)
                if t_raw is None:
                    continue
                total_l2 += 1
                y = 1.0 if bool(t_raw) else 0.0
                p = _safe_float(p_vals.get(key))
                if p is None:
                    missing_l2 += 1
                    continue
                p = _clip01(p)
                l2_brier_by_event[key].append((p - y) ** 2)

    gt_l3 = ground_truth.get("l3_gradients", {})
    pred_l3 = prediction.get("l3_gradients", {})
    missing_l3 = 0
    total_l3 = 0
    for pair_key, dates in gt_l3.items():
        for d, truth_vals in dates.items():
            t_val = _safe_float(truth_vals.get("delta_tmax_c"))
            if t_val is None:
                continue
            total_l3 += 1
            p_val = _safe_float(((pred_l3.get(pair_key) or {}).get(d) or {}).get("delta_tmax_c"))
            if p_val is None:
                missing_l3 += 1
                continue
            l3_errors.append(p_val - t_val)

    def _mae(errs: list[float]) -> float | None:
        return round(sum(abs(e) for e in errs) / len(errs), 4) if errs else None

    def _rmse(errs: list[float]) -> float | None:
        return round(math.sqrt(sum(e * e for e in errs) / len(errs)), 4) if errs else None

    l1_metrics = {
        var: {"mae": _mae(errs), "rmse": _rmse(errs), "n": len(errs)}
        for var, errs in l1_errors.items()
    }

    all_brier = [b for arr in l2_brier_by_event.values() for b in arr]
    l2_metrics = {
        "brier_overall": round(sum(all_brier) / len(all_brier), 4) if all_brier else None,
        "by_event": {
            k: round(sum(v) / len(v), 4) if v else None for k, v in l2_brier_by_event.items()
        },
        "n": len(all_brier),
    }

    l3_metrics = {
        "delta_tmax_mae": _mae(l3_errors),
        "delta_tmax_rmse": _rmse(l3_errors),
        "n": len(l3_errors),
    }

    # Normalized composite score in [0, 1] (higher is better):
    # - Temp score: exp(-avg(tmax_mae, tmin_mae) / 4.0)
    # - Precip score: exp(-precip_mae / 5.0)
    # - Wind score: exp(-wind_mae / 6.0)
    # - L2 Brier score: max(0, 1 - 4 * brier) (0.25 coin-flip -> 0.0; 0.0 -> 1.0)
    # - L3 Gradient score: exp(-l3_mae / 4.0)
    subscores: list[tuple[float, float]] = []
    temp_maes = [m for m in (l1_metrics["tmax_c"]["mae"], l1_metrics["tmin_c"]["mae"]) if m is not None]
    if temp_maes:
        subscores.append((0.40, math.exp(-(sum(temp_maes) / len(temp_maes)) / 4.0)))
    if l1_metrics["precip_mm"]["mae"] is not None:
        subscores.append((0.15, math.exp(-l1_metrics["precip_mm"]["mae"] / 5.0)))
    if l1_metrics["max_wind_kt"]["mae"] is not None:
        subscores.append((0.10, math.exp(-l1_metrics["max_wind_kt"]["mae"] / 6.0)))
    if l2_metrics["brier_overall"] is not None:
        subscores.append((0.25, max(0.0, 1.0 - 4.0 * l2_metrics["brier_overall"])))
    if l3_metrics["delta_tmax_mae"] is not None:
        subscores.append((0.10, math.exp(-l3_metrics["delta_tmax_mae"] / 4.0)))

    total_w = sum(w for w, _ in subscores)
    composite = round(sum(w * s for w, s in subscores) / total_w, 4) if total_w > 0 else 0.0

    # Completeness penalty if fields are missing
    total_expected = total_l1 + total_l2 + total_l3
    total_missing = missing_l1 + missing_l2 + missing_l3
    completeness = round(1.0 - (total_missing / total_expected), 4) if total_expected > 0 else 0.0
    final_score = round(composite * completeness, 4)

    category = prediction.get("category")
    if not category:
        ext_type = (prediction.get("external_source") or {}).get("model_type")
        if ext_type == "ai_weather":
            category = "ai_weather"
        elif ext_type == "nwp":
            category = "nwp_physics"
        elif prediction.get("model") == "persistence":
            category = "reference_baseline"
        elif prediction.get("model") == "ensemble_mean":
            category = "nwp_ensemble"
        elif "claude" in str(prediction.get("model", "")).lower() or "agent" in str(prediction.get("model", "")).lower():
            category = "llm_agent"
        else:
            category = "nwp_physics"

    telemetry = prediction.get("agent_telemetry")
    res: dict[str, Any] = {
        "model": prediction.get("model", "unknown"),
        "category": category,
        "pack_date": prediction.get("pack_date", ground_truth.get("pack_date")),
        "composite_score": final_score,
        "raw_composite": composite,
        "completeness": completeness,
        "l1": l1_metrics,
        "l2": l2_metrics,
        "l3": l3_metrics,
        "missing": {"l1": missing_l1, "l2": missing_l2, "l3": missing_l3},
    }
    if isinstance(telemetry, dict):
        res["agent_telemetry"] = telemetry
    return res
