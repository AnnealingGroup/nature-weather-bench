#!/usr/bin/env python3
"""Run Claude Code + DeepSeek baseline on a Nature Weather Bench pack.

Invokes the local `claude` CLI configured with DeepSeek API settings
(`/root/.config/annealing/deepseek-settings.json` by default) to generate
structured L1/L2/L3 forecasts for Track A (pure observations) or Track B
(multi-source NWP + METAR fusion).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def _extract_json_block(text: str) -> dict[str, Any]:
    text = text.strip()
    # Try direct JSON parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Try fenced ```json ... ```
    matches = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    for m in reversed(matches):
        try:
            return json.loads(m)
        except json.JSONDecodeError:
            continue
    # Try outermost braces
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        return json.loads(text[start : end + 1])
    raise ValueError(f"Could not extract valid JSON from Claude Code output:\n{text[:600]}")


def _build_prompt(pack: dict[str, Any], track: str, target_dates: list[str]) -> str:
    compact_stations: dict[str, Any] = {}
    for icao, sdata in pack["stations"].items():
        obs = sdata["track_a_observations"]
        entry: dict[str, Any] = {
            "meta": sdata["meta"],
            "metar_daily_past72h": obs.get("metar_daily_past72h", {}),
            "open_meteo_past_daily": obs.get("open_meteo_past_daily", {}),
            "latest_metar_raw": [r.get("raw") for r in (obs.get("recent_metar_raw") or [])[-3:]],
        }
        if track == "track_b":
            entry["nwp_forecasts"] = {
                m: {td: (days or {}).get(td) for td in target_dates}
                for m, days in (sdata.get("track_b_nwp_forecasts") or {}).items()
            }
        compact_stations[icao] = entry

    track_desc = (
        "Track A (Pure Observation Reasoning): You ONLY have past 72h METAR/station observations and station metadata. "
        "Reason from recent trends, geography, elevation, latitude, and synoptic inertia."
        if track == "track_a"
        else "Track B (Multi-Source Fusion Agent): You have past 72h METAR/station observations PLUS multi-model NWP "
        "(ECMWF IFS, GFS, ICON) forecasts. Synthesize multi-model divergence, correct local station bias from recent "
        "METAR actuals, and calibrate sharp event probabilities (snow, heavy rain >=10mm, cold snap >=6C Tmax drop)."
    )

    payload = {
        "pack_date": pack["pack_date"],
        "target_dates": target_dates,
        "l3_gradient_pairs": pack.get("l3_gradient_pairs", []),
        "stations": compact_stations,
    }

    return (
        f"You are an expert operational meteorologist evaluated on Nature Weather Bench ({track_desc}).\n"
        f"Forecast EVERY station and EVERY target_date listed below.\n"
        f"Return ONLY a single valid JSON object (no markdown commentary outside JSON) with this exact schema:\n"
        "{\n"
        f'  "model": "claude-code-deepseek-{track}",\n'
        f'  "track": "{track}",\n'
        f'  "pack_date": "{pack["pack_date"]}",\n'
        '  "l1_station": {\n'
        '    "<ICAO>": {\n'
        '      "<TARGET_DATE>": {"tmax_c": float, "tmin_c": float, "precip_mm": float, "max_wind_kt": float}\n'
        "    }\n"
        "  },\n"
        '  "l2_events": {\n'
        '    "<ICAO>": {\n'
        '      "<TARGET_DATE>": {"snow_prob": float_0_to_1, "heavy_rain_prob": float_0_to_1, "cold_snap_prob": float_0_to_1}\n'
        "    }\n"
        "  },\n"
        '  "l3_gradients": {\n'
        '    "<ICAO_A>-<ICAO_B>": {\n'
        '      "<TARGET_DATE>": {"delta_tmax_c": float}\n'
        "    }\n"
        "  }\n"
        "}\n\n"
        f"INPUT DATA:\n{json.dumps(payload, ensure_ascii=False)}\n"
    )


def run_claude_deepseek(
    pack_path: Path,
    track: str,
    out_path: Path,
    settings_path: Path,
    target_dates: list[str] | None = None,
    timeout_sec: int = 240,
) -> dict[str, Any]:
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    dates = target_dates or pack["target_dates"]
    prompt = _build_prompt(pack, track=track, target_dates=dates)

    env = os.environ.copy()
    for proxy_var in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env.pop(proxy_var, None)
    env.setdefault("IS_SANDBOX", "1")
    env.setdefault("CLAUDE_CONFIG_DIR", "/root/.claude-deepseek")

    cmd = [
        "claude",
        "--settings",
        str(settings_path),
        "-p",
        "--output-format",
        "text",
        "--no-session-persistence",
        "--tools",
        "",
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        res = subprocess.run(
            cmd,
            input=prompt,
            text=True,
            capture_output=True,
            cwd=tmpdir,
            env=env,
            timeout=timeout_sec,
        )
    if res.returncode != 0:
        raise RuntimeError(
            f"claude CLI failed (rc={res.returncode}):\nSTDERR: {res.stderr[:500]}\nSTDOUT: {res.stdout[:500]}"
        )

    pred = _extract_json_block(res.stdout)
    pred["model"] = f"claude-code-deepseek-{track}"
    pred["track"] = track
    pred["pack_date"] = pack["pack_date"]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(pred, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return pred


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Claude Code + DeepSeek baseline on a weather pack")
    parser.add_argument("--pack", required=True, help="Path to pack.json")
    parser.add_argument("--track", choices=("track_a", "track_b"), default="track_b")
    parser.add_argument("--out", required=True, help="Output prediction JSON path")
    parser.add_argument(
        "--settings",
        default="/root/.config/annealing/deepseek-settings.json",
        help="Path to Claude Code DeepSeek settings JSON",
    )
    parser.add_argument("--target-dates", default="", help="Comma-separated subset of target dates")
    args = parser.parse_args()

    dates = [d.strip() for d in args.target_dates.split(",") if d.strip()] or None
    pred = run_claude_deepseek(
        pack_path=Path(args.pack),
        track=args.track,
        out_path=Path(args.out),
        settings_path=Path(args.settings),
        target_dates=dates,
    )
    print(f"Saved {pred['model']} predictions for {len(pred.get('l1_station', {}))} stations -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
