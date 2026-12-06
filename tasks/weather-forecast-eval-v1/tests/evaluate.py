#!/usr/bin/env python3
"""Independent Nature-as-Verifier evaluator for Harbor task weather-forecast-eval-v1."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

PASS_MIN_COMPOSITE = 0.72


def _safe_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        f = float(val)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def score(pred: dict[str, Any], gt: dict[str, Any]) -> dict[str, Any]:
    l1_errs: dict[str, list[float]] = {"tmax_c": [], "tmin_c": [], "precip_mm": [], "max_wind_kt": []}
    l2_brier: list[float] = []
    l3_errs: list[float] = []

    total_expected = 0
    total_missing = 0

    for icao, dates in gt.get("l1_station", {}).items():
        for d, t_vals in dates.items():
            p_vals = (pred.get("l1_station", {}).get(icao) or {}).get(d) or {}
            for var in l1_errs:
                tv = _safe_float(t_vals.get(var))
                if tv is None:
                    continue
                total_expected += 1
                pv = _safe_float(p_vals.get(var))
                if pv is None:
                    total_missing += 1
                    continue
                l1_errs[var].append(pv - tv)

    for icao, dates in gt.get("l2_events", {}).items():
        for d, t_vals in dates.items():
            p_vals = (pred.get("l2_events", {}).get(icao) or {}).get(d) or {}
            for pk, tk in (("snow_prob", "snow"), ("heavy_rain_prob", "heavy_rain"), ("cold_snap_prob", "cold_snap")):
                tr = t_vals.get(tk)
                if tr is None:
                    continue
                total_expected += 1
                pv = _safe_float(p_vals.get(pk))
                if pv is None or pv < 0.0 or pv > 1.0:
                    total_missing += 1
                    continue
                l2_brier.append((pv - (1.0 if bool(tr) else 0.0)) ** 2)

    for pair_key, dates in gt.get("l3_gradients", {}).items():
        for d, t_vals in dates.items():
            tv = _safe_float(t_vals.get("delta_tmax_c"))
            if tv is None:
                continue
            total_expected += 1
            pv = _safe_float(((pred.get("l3_gradients", {}).get(pair_key) or {}).get(d) or {}).get("delta_tmax_c"))
            if pv is None:
                total_missing += 1
                continue
            l3_errs.append(pv - tv)

    def _mae(arr: list[float]) -> float | None:
        return round(sum(abs(x) for x in arr) / len(arr), 4) if arr else None

    tmax_mae = _mae(l1_errs["tmax_c"])
    tmin_mae = _mae(l1_errs["tmin_c"])
    precip_mae = _mae(l1_errs["precip_mm"])
    wind_mae = _mae(l1_errs["max_wind_kt"])
    brier = round(sum(l2_brier) / len(l2_brier), 4) if l2_brier else None
    l3_mae = _mae(l3_errs)

    subs = []
    t_maes = [x for x in (tmax_mae, tmin_mae) if x is not None]
    if t_maes:
        subs.append((0.40, math.exp(-(sum(t_maes) / len(t_maes)) / 4.0)))
    if precip_mae is not None:
        subs.append((0.15, math.exp(-precip_mae / 5.0)))
    if wind_mae is not None:
        subs.append((0.10, math.exp(-wind_mae / 6.0)))
    if brier is not None:
        subs.append((0.25, max(0.0, 1.0 - 4.0 * brier)))
    if l3_mae is not None:
        subs.append((0.10, math.exp(-l3_mae / 4.0)))

    total_w = sum(w for w, _ in subs)
    raw_comp = round(sum(w * s for w, s in subs) / total_w, 4) if total_w > 0 else 0.0
    completeness = round(1.0 - (total_missing / total_expected), 4) if total_expected > 0 else 0.0
    composite = round(raw_comp * completeness, 4)

    return {
        "composite_score": composite,
        "completeness": completeness,
        "tmax_mae_c": tmax_mae,
        "tmin_mae_c": tmin_mae,
        "precip_mae_mm": precip_mae,
        "wind_mae_kt": wind_mae,
        "l2_brier": brier,
        "l3_grad_mae_c": l3_mae,
        "missing_fields": total_missing,
        "total_fields": total_expected,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--ground-truth", required=True)
    parser.add_argument("--reward-out", required=True)
    parser.add_argument("--metrics-out", required=True)
    args = parser.parse_args()

    reward_path = Path(args.reward_out)
    metrics_path = Path(args.metrics_out)
    pred_path = Path(args.predictions)

    def _fail(reason: str, extra: dict[str, Any] | None = None) -> int:
        print(f"VERIFICATION FAILED: {reason}")
        payload = {"passed": False, "reason": reason, **(extra or {})}
        metrics_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        reward_path.write_text("0\n", encoding="utf-8")
        return 0

    if not pred_path.is_file():
        return _fail(f"Missing predictions file: {pred_path}")

    try:
        pred = json.loads(pred_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return _fail(f"Invalid JSON in predictions: {exc}")

    gt = json.loads(Path(args.ground_truth).read_text(encoding="utf-8"))
    metrics = score(pred, gt)

    if metrics["completeness"] < 1.0:
        return _fail(
            f"Incomplete predictions: missing {metrics['missing_fields']}/{metrics['total_fields']} fields",
            metrics,
        )

    if metrics["composite_score"] < PASS_MIN_COMPOSITE:
        return _fail(
            f"Composite score {metrics['composite_score']} < threshold {PASS_MIN_COMPOSITE}",
            metrics,
        )

    print(
        f"VERIFICATION PASSED: composite={metrics['composite_score']} "
        f"(Tmax MAE={metrics['tmax_mae_c']}C, Tmin MAE={metrics['tmin_mae_c']}C, L2 Brier={metrics['l2_brier']})"
    )
    metrics_path.write_text(json.dumps({"passed": True, **metrics}, indent=2) + "\n", encoding="utf-8")
    reward_path.write_text("1\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
