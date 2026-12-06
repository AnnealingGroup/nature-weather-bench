#!/usr/bin/env python3
"""Run Claude Code + DeepSeek full-tool agent on a Nature Weather Bench pack.

Invokes the local `claude` CLI configured with DeepSeek API settings
(`/root/.config/annealing/deepseek-settings.json` by default) with full agentic
tools enabled (`--tools default`, `--dangerously-skip-permissions`,
`--output-format stream-json --verbose`), records every tool invocation to a
trace file, and embeds `agent_telemetry` into the unified submission JSON.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _extract_json_block(text: str) -> dict[str, Any]:
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    matches = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    for m in reversed(matches):
        try:
            return json.loads(m)
        except json.JSONDecodeError:
            continue
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        return json.loads(text[start : end + 1])
    raise ValueError(f"Could not extract valid JSON from agent output:\n{text[:600]}")


def _summarize_tool_input(name: str, inp: Any) -> str:
    if not isinstance(inp, dict):
        return str(inp)[:160]
    if name == "Bash":
        cmd = str(inp.get("command") or "")
        desc = str(inp.get("description") or "")
        return (f"{desc}: {cmd}" if desc else cmd).replace("\n", " ")[:220]
    if name in ("Read", "Write", "Edit"):
        return str(inp.get("file_path") or inp.get("path") or "")[:180]
    if name in ("WebFetch", "WebSearch"):
        return str(inp.get("url") or inp.get("query") or "")[:180]
    return json.dumps(inp, ensure_ascii=False)[:180]


def _build_prompt(
    pack: dict[str, Any],
    target_dates: list[str],
    mode: str,
    model_name: str,
) -> str:
    pack_date = pack["pack_date"]
    icaos = list(pack["stations"].keys())
    pairs = [p["pair"] for p in pack.get("l3_gradient_pairs", [])]

    if mode == "live":
        tool_guidance = (
            "TOOLS & LIVE DATA POLICY (LIVE FORWARD MODE):\n"
            f"- All target dates ({', '.join(target_dates)}) are strictly in the future relative to today.\n"
            "- You have FULL access to Bash (Python 3, curl, urllib), Read, Write, Edit, WebFetch, and WebSearch.\n"
            "- You SHOULD actively use tools to maximize forecast accuracy (keep total workflow concise and complete within ~3 minutes):\n"
            "  1. Write & run a Python script via Bash to inspect `pack.json`, compute 72h station-vs-NWP biases "
            "(METAR actuals vs. Open-Meteo past daily), inspect raw METAR weather codes (`-SN`, `RA`, `BR`, wind gusts), "
            "and analyze multi-model spread across ECMWF IFS / GFS / ICON.\n"
            "  2. In ONE batched Python script (using `urllib.request` with `timeout=10` per call, skipping any slow endpoint), "
            "query live public meteorological APIs — e.g., Open-Meteo batch forecast API (`latitude=...,...&longitude=...,...` "
            "with `models=ecmwf_aifs025_single,ukmo_seamless`) and NOAA AviationWeather batch METAR (`ids=ICAO1,ICAO2,...&format=json`).\n"
            "  3. Synthesize all sources in Python, write `./predictions.json` in your current working directory, "
            "and run a Python verification script to confirm 100% completeness across all 12 stations and all target_dates, "
            "finite numbers, probabilities in [0, 1], and exact L3 gradient consistency (`delta_tmax_c = round(tmax(A) - tmax(B), 2)`).\n"
        )
    else:
        tool_guidance = (
            "TOOLS & ANTI-LEAKAGE POLICY (RETROSPECTIVE MODE):\n"
            f"- Target date(s) ({', '.join(target_dates)}) have already occurred; to preserve strict anti-leakage, "
            "DO NOT access the internet or fetch any observations/forecasts after pack_date "
            f"`{pack_date}`.\n"
            "- You SHOULD actively use local tools (Bash, Python 3, Read, Write) to:\n"
            "  1. Load `./pack.json` in Python and quantitatively compute per-station METAR-vs-NWP historical bias "
            "corrections from the past 72h observations (`metar_daily_past72h` vs `open_meteo_past_daily`).\n"
            "  2. Parse all `recent_metar_raw` strings (e.g., `-SN`, `SN`, `RA`, `BR`, temperature/dewpoint trends, "
            "wind gusts) and measure multi-model spread across ECMWF IFS, GFS, and ICON.\n"
            "  3. Perform weighted multi-model fusion + station bias correction + calibrated L2 event probabilities "
            "(snow, heavy rain >= 10mm, cold snap >= 6°C Tmax drop from previous day).\n"
            "  4. Write `./predictions.json` and run a Python validation check confirming 100% completeness across all "
            "stations, dates, L1/L2/L3 keys, probabilities in [0, 1], and exact `delta_tmax_c` consistency.\n"
        )

    return (
        "You are an expert operational meteorologist agent evaluated on Nature Weather Bench (unified forecasting task).\n"
        f"The timestamp-locked input pack is at `./pack.json` (pack_date={pack_date}).\n"
        f"Stations ({len(icaos)}): {', '.join(icaos)}\n"
        f"Target dates to forecast: {', '.join(target_dates)}\n"
        f"L3 gradient pairs: {', '.join(pairs)}\n\n"
        f"{tool_guidance}\n"
        "REQUIRED OUTPUT FILE: `./predictions.json` with this exact JSON schema:\n"
        "{\n"
        f'  "model": "{model_name}",\n'
        '  "category": "llm_agent",\n'
        f'  "pack_date": "{pack_date}",\n'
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
        "After writing and validating `./predictions.json`, finish with a concise 2-line summary of the tools you used and key forecast adjustments.\n"
    )


def run_claude_deepseek(
    pack_path: Path,
    out_path: Path,
    settings_path: Path,
    model_name: str = "claude-code-deepseek-agent",
    target_dates: list[str] | None = None,
    mode: str = "auto",
    trace_path: Path | None = None,
    timeout_sec: int = 420,
) -> dict[str, Any]:
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    dates = target_dates or pack["target_dates"]
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    effective_mode = mode
    if mode == "auto":
        effective_mode = "retrospective" if min(dates) <= today_utc else "live"

    prompt = _build_prompt(pack, target_dates=dates, mode=effective_mode, model_name=model_name)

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
        "stream-json",
        "--verbose",
        "--no-session-persistence",
        "--dangerously-skip-permissions",
        "--tools",
        "default",
    ]
    if effective_mode == "retrospective":
        # Strictly prevent web leakage on already-matured historical dates while keeping full local tools
        cmd.extend(["--disallowed-tools", "WebFetch,WebSearch"])

    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="nwb-agent-") as tmpdir:
        tmp_path = Path(tmpdir)
        # Write pack.json with only requested target_dates if subset was requested
        pack_for_agent = dict(pack)
        pack_for_agent["target_dates"] = dates
        (tmp_path / "pack.json").write_text(
            json.dumps(pack_for_agent, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        res = subprocess.run(
            cmd,
            input=prompt,
            text=True,
            capture_output=True,
            cwd=tmpdir,
            env=env,
            timeout=timeout_sec,
        )
        duration_sec = round(time.monotonic() - t0, 2)

        if res.returncode != 0:
            raise RuntimeError(
                f"claude CLI failed (rc={res.returncode}):\nSTDERR: {res.stderr[:500]}\nSTDOUT: {res.stdout[:500]}"
            )

        # Parse stream-json telemetry
        tool_events: list[dict[str, Any]] = []
        tool_counts: Counter[str] = Counter()
        turns = 0
        final_text = ""
        network_bash_calls = 0

        for line in res.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            etype = ev.get("type")
            if etype == "assistant":
                turns += 1
                for block in (ev.get("message") or {}).get("content") or []:
                    if block.get("type") == "tool_use":
                        tname = str(block.get("name") or "unknown")
                        tinp = block.get("input")
                        summary = _summarize_tool_input(tname, tinp)
                        tool_counts[tname] += 1
                        if tname == "Bash" and any(
                            tok in summary.lower() for tok in ("http://", "https://", "curl ", "urllib", "requests.")
                        ):
                            network_bash_calls += 1
                        tool_events.append(
                            {
                                "turn": turns,
                                "tool": tname,
                                "input_summary": summary,
                            }
                        )
            elif etype == "result":
                final_text = str(ev.get("result") or "")

        pred_file = tmp_path / "predictions.json"
        if pred_file.is_file():
            pred = json.loads(pred_file.read_text(encoding="utf-8"))
        else:
            pred = _extract_json_block(final_text)

    if effective_mode == "retrospective" and network_bash_calls > 0:
        raise RuntimeError(
            f"Anti-leakage audit failed: {network_bash_calls} network Bash call(s) detected in retrospective mode!"
        )

    rel_trace = None
    if trace_path is not None:
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        trace_payload = {
            "model": model_name,
            "pack_date": pack["pack_date"],
            "target_dates": dates,
            "mode": effective_mode,
            "recorded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "duration_sec": duration_sec,
            "turns": turns,
            "tool_calls_total": sum(tool_counts.values()),
            "tool_calls_by_name": dict(sorted(tool_counts.items())),
            "network_api_calls": network_bash_calls + tool_counts.get("WebFetch", 0) + tool_counts.get("WebSearch", 0),
            "tool_events": tool_events,
            "final_summary": final_text[:2000],
        }
        trace_path.write_text(json.dumps(trace_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        rel_trace = str(trace_path)

    pred["model"] = model_name
    pred["category"] = "llm_agent"
    pred.pop("track", None)
    pred["pack_date"] = pack["pack_date"]
    pred["agent_telemetry"] = {
        "runner": "claude-code+deepseek-flash",
        "mode": effective_mode,
        "tools_enabled": "default" if effective_mode == "live" else "default (web disabled for anti-leakage)",
        "turns": turns,
        "duration_sec": duration_sec,
        "tool_calls_total": sum(tool_counts.values()),
        "tool_calls_by_name": dict(sorted(tool_counts.items())),
        "network_api_calls": network_bash_calls + tool_counts.get("WebFetch", 0) + tool_counts.get("WebSearch", 0),
        "trace_file": rel_trace,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(pred, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return pred


def main() -> int:
    parser = argparse.ArgumentParser(description="Run full-tool Claude Code + DeepSeek agent on a weather pack")
    parser.add_argument("--pack", required=True, help="Path to pack.json")
    parser.add_argument("--out", required=True, help="Output prediction JSON path")
    parser.add_argument("--model-name", default="claude-code-deepseek-agent", help="Model identifier in output JSON")
    parser.add_argument(
        "--mode",
        choices=("auto", "live", "retrospective"),
        default="auto",
        help="Tool/anti-leakage mode (auto detects from target_dates vs today UTC)",
    )
    parser.add_argument(
        "--trace-out",
        default="",
        help="Optional path to save full tool-use trajectory JSON (defaults to trajectories/<pack_date>/<model>.trace.json)",
    )
    parser.add_argument(
        "--settings",
        default="/root/.config/annealing/deepseek-settings.json",
        help="Path to Claude Code DeepSeek settings JSON",
    )
    parser.add_argument("--target-dates", default="", help="Comma-separated subset of target dates")
    parser.add_argument("--timeout", type=int, default=420, help="Agent execution timeout in seconds")
    args = parser.parse_args()

    pack_path = Path(args.pack)
    pack_date = json.loads(pack_path.read_text(encoding="utf-8"))["pack_date"]
    trace_path = (
        Path(args.trace_out)
        if args.trace_out
        else Path("trajectories") / pack_date / f"{args.model_name}.trace.json"
    )
    dates = [d.strip() for d in args.target_dates.split(",") if d.strip()] or None
    pred = run_claude_deepseek(
        pack_path=pack_path,
        out_path=Path(args.out),
        settings_path=Path(args.settings),
        model_name=args.model_name,
        target_dates=dates,
        mode=args.mode,
        trace_path=trace_path,
        timeout_sec=args.timeout,
    )
    tel = pred.get("agent_telemetry") or {}
    print(
        f"Saved {pred['model']} ({len(pred.get('l1_station', {}))} stations) -> {args.out} | "
        f"mode={tel.get('mode')} turns={tel.get('turns')} tools={tel.get('tool_calls_total')} "
        f"{tel.get('tool_calls_by_name')} ({tel.get('duration_sec')}s)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
