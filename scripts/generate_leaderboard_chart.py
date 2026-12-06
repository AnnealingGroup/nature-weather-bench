#!/usr/bin/env python3
"""Generate Artificial Analysis-style leaderboard charts for Nature Weather Bench.

Reads:
  - `leaderboard/leaderboard.json` -> writes `assets/leaderboard.png`
  - `external_benchmarks/public_benchmarks_sync.json` (if present)
    -> writes `assets/external_benchmarks_comparison.png`
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np


DISPLAY_META: dict[str, dict[str, str]] = {
    "claude-code-deepseek-track_b": {
        "label": "Claude Code + DeepSeek",
        "short": "CC + DeepSeek (B)",
        "badge": "Track B · LLM Agent",
        "category": "agent_b",
    },
    "ecmwf_ifs025": {
        "label": "ECMWF IFS 0.25°",
        "short": "ECMWF IFS 0.25°",
        "badge": "NWP · ECMWF",
        "category": "nwp",
    },
    "ensemble_mean": {
        "label": "3-Model NWP Ensemble",
        "short": "NWP Ensemble (3)",
        "badge": "Track B · NWP Ens",
        "category": "nwp_ens",
    },
    "ukmo_seamless": {
        "label": "UKMO Unified Model",
        "short": "UKMO (UK)",
        "badge": "Ext NWP · UK Met",
        "category": "nwp",
    },
    "gfs_seamless": {
        "label": "NOAA GFS Seamless",
        "short": "NOAA GFS",
        "badge": "NWP · NOAA",
        "category": "nwp",
    },
    "ecmwf_aifs025_single": {
        "label": "ECMWF AIFS 0.25° (AI)",
        "short": "ECMWF AIFS (AI)",
        "badge": "FINAL-Bench · AI",
        "category": "ai_weather",
    },
    "icon_seamless": {
        "label": "DWD ICON Seamless",
        "short": "DWD ICON",
        "badge": "NWP · DWD",
        "category": "nwp",
    },
    "ecmwf_ifs": {
        "label": "ECMWF IFS 9km HRES",
        "short": "ECMWF IFS 9km",
        "badge": "Ext NWP · ECMWF",
        "category": "nwp",
    },
    "jma_seamless": {
        "label": "JMA GSM Seamless",
        "short": "JMA GSM (JP)",
        "badge": "FINAL-Bench · NWP",
        "category": "nwp",
    },
    "ncep_aigfs025": {
        "label": "NOAA AIGFS 0.25° (AI)",
        "short": "NOAA AIGFS (AI)",
        "badge": "FINAL-Bench · AI",
        "category": "ai_weather",
    },
    "meteofrance_seamless": {
        "label": "Météo-France ARPEGE",
        "short": "Météo-France",
        "badge": "Ext NWP · France",
        "category": "nwp",
    },
    "cma_grapes_global": {
        "label": "CMA GRAPES Global",
        "short": "CMA GRAPES (CN)",
        "badge": "Ext NWP · CMA",
        "category": "nwp",
    },
    "gem_seamless": {
        "label": "ECCC GEM Seamless",
        "short": "ECCC GEM (CA)",
        "badge": "FINAL-Bench · NWP",
        "category": "nwp",
    },
    "persistence": {
        "label": "Persistence Baseline",
        "short": "Persistence (A)",
        "badge": "Track A · Obs",
        "category": "base_a",
    },
    "claude-code-deepseek-track_a": {
        "label": "Claude Code + DeepSeek (Obs)",
        "short": "CC + DeepSeek (A)",
        "badge": "Track A · LLM Agent",
        "category": "agent_a",
    },
}

PALETTE = {
    "agent_b": "#4F46E5",     # Indigo (Hero LLM Agent Track B)
    "ai_weather": "#10B981",  # Emerald (Operational AI Weather Models)
    "nwp_ens": "#0284C7",     # Deep Sky (NWP Ensemble)
    "nwp": "#38BDF8",         # Sky Blue (Physics NWP Models)
    "base_a": "#94A3B8",      # Slate (Persistence)
    "agent_a": "#F97316",     # Orange (LLM Agent Track A)
}

BG_PAGE = "#F8FAFC"
BG_CARD = "#FFFFFF"
BORDER = "#E2E8F0"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
TEXT_LIGHT = "#64748B"
GRID_COLOR = "#E2E8F0"
BEST_BG = "#DCFCE7"
BEST_FG = "#166534"


def _meta(model_id: str) -> dict[str, str]:
    return DISPLAY_META.get(
        model_id,
        {
            "label": model_id,
            "short": model_id[:16],
            "badge": "Model",
            "category": "nwp",
        },
    )


def _draw_card(fig: plt.Figure, bbox: tuple[float, float, float, float]) -> None:
    x, y, w, h = bbox
    rect = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.003,rounding_size=0.010",
        transform=fig.transFigure,
        facecolor=BG_CARD,
        edgecolor=BORDER,
        linewidth=1.1,
        zorder=-10,
    )
    fig.add_artist(rect)


def generate_chart(repo_root: Path, out_path: Path) -> None:
    lb_path = repo_root / "leaderboard" / "leaderboard.json"
    data: dict[str, Any] = json.loads(lb_path.read_text(encoding="utf-8"))
    standings: list[dict[str, Any]] = data["standings"]
    updated_utc: str = data.get("updated_at_utc", "")

    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Liberation Sans", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    n = len(standings)
    fig_h = 16.8 if n >= 12 else 12.0
    fig = plt.figure(figsize=(15.6, fig_h), dpi=180, facecolor=BG_PAGE)

    # ── Header ───────────────────────────────────────────────────────────────
    pill = patches.FancyBboxPatch(
        (0.032, 0.957),
        0.315,
        0.021,
        boxstyle="round,pad=0.002,rounding_size=0.006",
        transform=fig.transFigure,
        facecolor="#EEF2FF",
        edgecolor="#C7D2FE",
        linewidth=0.9,
    )
    fig.patches.append(pill)
    fig.text(
        0.041,
        0.9675,
        "NATURE WEATHER BENCH  ·  UNIFIED PUBLIC LEADERBOARD",
        fontsize=8.6,
        fontweight="bold",
        color="#4338CA",
        va="center",
    )

    fig.text(
        0.032,
        0.934,
        f"Weather Forecasting Benchmark: LLM Agents vs. AI Weather & Global NWP ({n} Models)",
        fontsize=17.5,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.032,
        0.914,
        f"Nature-as-Verifier Settlement  ·  Pack 2026-12-05 → 2026-12-06 UTC (12 ICAO Stations, 85 L1/L2/L3 Items, 100% Aligned)  ·  Updated {updated_utc}",
        fontsize=9.4,
        color=TEXT_MUTED,
        va="center",
    )

    legend_items = [
        ("Track B · LLM Agent", PALETTE["agent_b"]),
        ("AI Weather (AIFS / AIGFS)", PALETTE["ai_weather"]),
        ("Track B · NWP Ensemble", PALETTE["nwp_ens"]),
        ("Global NWP (9 Agencies)", PALETTE["nwp"]),
        ("Track A · Persistence", PALETTE["base_a"]),
        ("Track A · Pure Obs Agent", PALETTE["agent_a"]),
    ]
    x_cursor = 0.032
    by = 0.892
    for lname, lcol in legend_items:
        fig.patches.append(
            patches.FancyBboxPatch(
                (x_cursor, by - 0.004),
                0.010,
                0.009,
                boxstyle="round,pad=0.001,rounding_size=0.002",
                transform=fig.transFigure,
                facecolor=lcol,
                edgecolor="none",
            )
        )
        fig.text(x_cursor + 0.014, by + 0.0005, lname, fontsize=8.2, color=TEXT_MUTED, va="center")
        x_cursor += 0.028 + len(lname) * 0.0052

    # ── Card Backgrounds ─────────────────────────────────────────────────────
    _draw_card(fig, (0.032, 0.592, 0.936, 0.285))  # Row 1: Composite Score
    _draw_card(fig, (0.032, 0.305, 0.456, 0.272))  # Row 2 Left: Temp MAE
    _draw_card(fig, (0.512, 0.305, 0.456, 0.272))  # Row 2 Right: L2 Brier
    _draw_card(fig, (0.032, 0.036, 0.936, 0.254))  # Row 3: Full Scorecard Table

    # ── Panel 1: Composite Score (Hero Bar Chart) ────────────────────────────
    fig.text(
        0.048,
        0.861,
        "Composite Weather Skill Index (Higher is Better)",
        fontsize=11.8,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.048,
        0.845,
        "Weighted score: 40% Temperature MAE + 25% L2 Extreme Event Brier + 15% Precip MAE + 10% Wind MAE + 10% L3 Gradient MAE",
        fontsize=8.4,
        color=TEXT_LIGHT,
        va="center",
    )

    ax1 = fig.add_axes([0.255, 0.608, 0.680, 0.224], zorder=5)
    ax1.set_facecolor(BG_CARD)

    y_pos = np.arange(n)[::-1]
    scores = [row["composite_score"] for row in standings]
    colors = [PALETTE[_meta(row["model"])["category"]] for row in standings]

    bars = ax1.barh(y_pos, scores, height=0.66, color=colors, edgecolor="none", zorder=3)

    ax1.set_xlim(0.0, 0.96)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(
        [f"#{i + 1:2d}  {_meta(r['model'])['label']}" for i, r in enumerate(standings)],
        fontsize=8.8,
        color=TEXT_DARK,
    )
    ax1.get_yticklabels()[0].set_fontweight("bold")
    ax1.get_yticklabels()[0].set_color("#312E81")

    ax1.xaxis.grid(True, linestyle="--", alpha=0.65, color=GRID_COLOR, zorder=0)
    ax1.set_axisbelow(True)
    for spine in ("top", "right"):
        ax1.spines[spine].set_visible(False)
    ax1.spines["left"].set_color(BORDER)
    ax1.spines["bottom"].set_color(BORDER)
    ax1.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=8.4)
    ax1.tick_params(axis="y", length=0, pad=8)

    for i, (bar, row) in enumerate(zip(bars, standings)):
        val = row["composite_score"]
        badge = _meta(row["model"])["badge"]
        is_top = i == 0
        ax1.text(
            val + 0.010,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}",
            va="center",
            ha="left",
            fontsize=8.9 if is_top else 8.4,
            fontweight="bold" if is_top else "normal",
            color="#312E81" if is_top else TEXT_DARK,
        )
        ax1.text(
            val + 0.058,
            bar.get_y() + bar.get_height() / 2,
            f"({badge})",
            va="center",
            ha="left",
            fontsize=7.6,
            color=TEXT_LIGHT,
        )

    # ── Panel 2 (Left): L1 Temperature MAE (Tmax & Tmin) ────────────────────
    fig.text(
        0.048,
        0.562,
        "L1 Station Temperature Error (MAE °C ↓)",
        fontsize=10.8,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.048,
        0.547,
        "Lower is better · Tmax MAE (dark) vs. Tmin MAE (light) · Pure NOAA METAR verified",
        fontsize=8.1,
        color=TEXT_LIGHT,
        va="center",
    )

    ax2 = fig.add_axes([0.155, 0.322, 0.316, 0.214], zorder=5)
    ax2.set_facecolor(BG_CARD)

    tmax_vals = [r["tmax_mae_c"] for r in standings]
    tmin_vals = [r["tmin_mae_c"] for r in standings]
    h = 0.36

    ax2.barh(y_pos + h / 2, tmax_vals, height=h, color="#4F46E5", label="Tmax MAE", zorder=3)
    ax2.barh(y_pos - h / 2, tmin_vals, height=h, color="#93C5FD", label="Tmin MAE", zorder=3)

    ax2.set_xlim(0, max(max(tmax_vals), max(tmin_vals)) + 0.85)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([_meta(r["model"])["short"] for r in standings], fontsize=7.6, color=TEXT_DARK)
    ax2.xaxis.grid(True, linestyle="--", alpha=0.65, color=GRID_COLOR, zorder=0)
    ax2.set_axisbelow(True)
    for spine in ("top", "right"):
        ax2.spines[spine].set_visible(False)
    ax2.spines["left"].set_color(BORDER)
    ax2.spines["bottom"].set_color(BORDER)
    ax2.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=7.8)
    ax2.tick_params(axis="y", length=0, pad=5)

    for yp, tx, tn in zip(y_pos, tmax_vals, tmin_vals):
        ax2.text(tx + 0.06, yp + h / 2, f"{tx:.2f}°", va="center", ha="left", fontsize=6.7, color=TEXT_DARK, fontweight="bold")
        ax2.text(tn + 0.06, yp - h / 2, f"{tn:.2f}°", va="center", ha="left", fontsize=6.5, color=TEXT_MUTED)

    ax2.legend(loc="lower right", frameon=True, facecolor=BG_CARD, edgecolor=BORDER, fontsize=7.5)

    # ── Panel 3 (Right): L2 Extreme Event Brier Score ───────────────────────
    fig.text(
        0.528,
        0.562,
        "L2 Extreme Event Calibration (Brier Score ↓)",
        fontsize=10.8,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.528,
        0.547,
        "Lower is better · Snow, Heavy Rain (≥10mm) & Cold Snap (≥6°C drop)",
        fontsize=8.1,
        color=TEXT_LIGHT,
        va="center",
    )

    ax3 = fig.add_axes([0.635, 0.322, 0.316, 0.214], zorder=5)
    ax3.set_facecolor(BG_CARD)

    brier_vals = [r["l2_brier"] for r in standings]
    best_brier = min(brier_vals)
    bars3 = ax3.barh(y_pos, brier_vals, height=0.62, color=colors, edgecolor="none", zorder=3)

    ax3.set_xlim(0, max(brier_vals) + 0.038)
    ax3.set_yticks(y_pos)
    ax3.set_yticklabels([_meta(r["model"])["short"] for r in standings], fontsize=7.6, color=TEXT_DARK)
    ax3.xaxis.grid(True, linestyle="--", alpha=0.65, color=GRID_COLOR, zorder=0)
    ax3.set_axisbelow(True)
    for spine in ("top", "right"):
        ax3.spines[spine].set_visible(False)
    ax3.spines["left"].set_color(BORDER)
    ax3.spines["bottom"].set_color(BORDER)
    ax3.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=7.8)
    ax3.tick_params(axis="y", length=0, pad=5)

    for bar, val in zip(bars3, brier_vals):
        is_best = val == best_brier
        ax3.text(
            val + 0.0025,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.4f}" + (" ★" if is_best else ""),
            va="center",
            ha="left",
            fontsize=7.3,
            fontweight="bold" if is_best else "normal",
            color=BEST_FG if is_best else TEXT_DARK,
        )

    # ── Panel 4 (Bottom): Full Scorecard Table ──────────────────────────────
    fig.text(
        0.048,
        0.276,
        f"Full Verified Metrics Breakdown ({n} Models · Same 12 Stations · Same UTC Window)",
        fontsize=10.8,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.952,
        0.276,
        "Green cells indicate best performance per column",
        fontsize=8.1,
        color=TEXT_LIGHT,
        va="center",
        ha="right",
    )

    ax_tbl = fig.add_axes([0.044, 0.044, 0.912, 0.220], zorder=5)
    ax_tbl.axis("off")

    cols = [
        "Rank",
        "Model / Agent",
        "Category",
        "Composite ↑",
        "Tmax MAE ↓",
        "Tmin MAE ↓",
        "Precip MAE ↓",
        "Wind MAE ↓",
        "L2 Brier ↓",
        "L3 Grad ↓",
    ]
    best = {
        "composite_score": max(r["composite_score"] for r in standings),
        "tmax_mae_c": min(r["tmax_mae_c"] for r in standings),
        "tmin_mae_c": min(r["tmin_mae_c"] for r in standings),
        "precip_mae_mm": min(r["precip_mae_mm"] for r in standings),
        "wind_mae_kt": min(r["wind_mae_kt"] for r in standings),
        "l2_brier": min(r["l2_brier"] for r in standings),
        "l3_grad_mae_c": min(r["l3_grad_mae_c"] for r in standings),
    }

    cell_text = []
    for i, r in enumerate(standings):
        meta = _meta(r["model"])
        cell_text.append([
            f"#{i + 1}",
            meta["label"],
            meta["badge"],
            f"{r['composite_score']:.3f}",
            f"{r['tmax_mae_c']:.2f} °C",
            f"{r['tmin_mae_c']:.2f} °C",
            f"{r['precip_mae_mm']:.2f} mm",
            f"{r['wind_mae_kt']:.2f} kt",
            f"{r['l2_brier']:.4f}",
            f"{r['l3_grad_mae_c']:.2f} °C",
        ])

    col_widths = [0.048, 0.225, 0.145, 0.088, 0.086, 0.086, 0.090, 0.082, 0.078, 0.072]
    table = ax_tbl.table(
        cellText=cell_text,
        colLabels=cols,
        colWidths=col_widths,
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(7.6)
    table.scale(1.0, 1.08)

    metric_keys = [
        None,
        None,
        None,
        "composite_score",
        "tmax_mae_c",
        "tmin_mae_c",
        "precip_mae_mm",
        "wind_mae_kt",
        "l2_brier",
        "l3_grad_mae_c",
    ]

    for (row_idx, col_idx), cell in table.get_celld().items():
        cell.set_edgecolor(BORDER)
        cell.set_linewidth(0.5)
        if row_idx == 0:
            cell.set_facecolor("#F1F5F9")
            cell.set_text_props(weight="bold", color=TEXT_DARK, fontsize=7.6)
            if col_idx in (1, 2):
                cell.set_text_props(ha="left", weight="bold", color=TEXT_DARK, fontsize=7.6)
        else:
            r = standings[row_idx - 1]
            bg = "#FFFFFF" if row_idx % 2 == 1 else "#F8FAFC"
            fg = TEXT_DARK
            weight = "normal"

            if col_idx in (1, 2):
                cell.set_text_props(ha="left")
                if row_idx == 1 and col_idx == 1:
                    weight = "bold"
                    fg = "#312E81"
            if col_idx == 0 and row_idx == 1:
                weight = "bold"
                fg = "#312E81"

            mkey = metric_keys[col_idx]
            if mkey is not None and r[mkey] == best[mkey]:
                bg = BEST_BG
                fg = BEST_FG
                weight = "bold"

            cell.set_facecolor(bg)
            cell.set_text_props(weight=weight, color=fg)

    # ── Footer ───────────────────────────────────────────────────────────────
    fig.text(
        0.032,
        0.015,
        "Source: AnnealingGroup/nature-weather-bench  ·  Ground Truth: NOAA METAR + Open-Meteo  ·  External Models: Open-Meteo Previous Runs API (previous_day1) & FINAL-Bench Suite",
        fontsize=8.0,
        color=TEXT_LIGHT,
        va="center",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor=BG_PAGE)
    plt.close(fig)
    print(f"Generated leaderboard chart -> {out_path}")


def generate_external_comparison_chart(repo_root: Path, out_path: Path) -> None:
    sync_path = repo_root / "external_benchmarks" / "public_benchmarks_sync.json"
    if not sync_path.is_file():
        return
    data = json.loads(sync_path.read_text(encoding="utf-8"))
    summary_5c = data["final_bench_5city_2026_12_06"]["summary_vs_nwb_metar"]
    ytd_ref = data["final_bench_2026_ytd_reference"]

    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Liberation Sans", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    fig = plt.figure(figsize=(15.0, 7.6), dpi=180, facecolor=BG_PAGE)

    # Header
    pill = patches.FancyBboxPatch(
        (0.035, 0.915),
        0.34,
        0.036,
        boxstyle="round,pad=0.003,rounding_size=0.008",
        transform=fig.transFigure,
        facecolor="#ECFDF5",
        edgecolor="#A7F3D0",
        linewidth=0.9,
    )
    fig.patches.append(pill)
    fig.text(
        0.045,
        0.933,
        "CROSS-BENCHMARK ALIGNMENT  ·  FINAL-BENCH × NWB",
        fontsize=8.6,
        fontweight="bold",
        color="#065F46",
        va="center",
    )
    fig.text(
        0.035,
        0.872,
        "External Public Benchmark Comparison: FINAL-Bench Overlap & 2026 YTD Reference",
        fontsize=16.5,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.035,
        0.836,
        "Left: 5 directly overlapping cities (Beijing, New York, Chicago, Madrid, Johannesburg) on 2026-12-06 vs. NOAA METAR  ·  Right: FINAL-Bench 2026 YTD 24-city ERA5 reference",
        fontsize=9.0,
        color=TEXT_MUTED,
        va="center",
    )

    _draw_card(fig, (0.035, 0.085, 0.452, 0.720))
    _draw_card(fig, (0.513, 0.085, 0.452, 0.720))

    # Left Panel: 5-City Overlap on 2026-12-06
    fig.text(0.052, 0.775, "5 Overlapping Cities (2026-12-06 Tmax MAE °C ↓)", fontsize=11.0, fontweight="bold", color=TEXT_DARK, va="center")
    fig.text(0.052, 0.746, "ZBAA · KJFK · KORD · LEMD · FAOR (scored vs. NWB NOAA METAR)", fontsize=8.3, color=TEXT_LIGHT, va="center")

    ax_l = fig.add_axes([0.195, 0.125, 0.272, 0.590], zorder=5)
    ax_l.set_facecolor(BG_CARD)

    y_l = np.arange(len(summary_5c))[::-1]
    vals_l = [r["tmax_mae_c"] for r in summary_5c]
    cols_l = []
    labels_l = []
    for r in summary_5c:
        m = r["model"]
        if m == "claude-code-deepseek-track_b":
            cols_l.append(PALETTE["agent_b"])
            labels_l.append("CC + DeepSeek (NWB)")
        elif m in ("ecmwf_aifs025_single", "ncep_aigfs025"):
            cols_l.append(PALETTE["ai_weather"])
            labels_l.append(_meta(m)["short"] + " (FB)")
        elif m == "metno_seamless":
            cols_l.append(PALETTE["nwp"])
            labels_l.append("MET Norway (FB)")
        else:
            cols_l.append(PALETTE["nwp"])
            labels_l.append(_meta(m)["short"] + " (FB)")

    bars_l = ax_l.barh(y_l, vals_l, height=0.60, color=cols_l, zorder=3)
    ax_l.set_xlim(0, max(vals_l) + 1.1)
    ax_l.set_yticks(y_l)
    ax_l.set_yticklabels(labels_l, fontsize=8.6, color=TEXT_DARK)
    ax_l.xaxis.grid(True, linestyle="--", alpha=0.65, color=GRID_COLOR, zorder=0)
    ax_l.set_axisbelow(True)
    for sp in ("top", "right"):
        ax_l.spines[sp].set_visible(False)
    ax_l.spines["left"].set_color(BORDER)
    ax_l.spines["bottom"].set_color(BORDER)
    ax_l.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=8.2)
    ax_l.tick_params(axis="y", length=0, pad=6)

    for i, (bar, r) in enumerate(zip(bars_l, summary_5c)):
        ax_l.text(
            r["tmax_mae_c"] + 0.08,
            bar.get_y() + bar.get_height() / 2,
            f"{r['tmax_mae_c']:.2f}°C",
            va="center",
            ha="left",
            fontsize=8.3,
            fontweight="bold" if i == 0 else "normal",
            color="#312E81" if r["model"] == "claude-code-deepseek-track_b" else TEXT_DARK,
        )

    # Right Panel: FINAL-Bench 2026 YTD Reference (24 Cities, 1-day Tmax RMSE vs ERA5)
    fig.text(0.530, 0.775, "FINAL-Bench 2026 YTD Reference (1-Day Tmax RMSE °C ↓)", fontsize=11.0, fontweight="bold", color=TEXT_DARK, va="center")
    fig.text(0.530, 0.746, "24 global cities · Local day vs. Copernicus ERA5 (through 2026-11-10)", fontsize=8.3, color=TEXT_LIGHT, va="center")

    ax_r = fig.add_axes([0.678, 0.125, 0.268, 0.590], zorder=5)
    ax_r.set_facecolor(BG_CARD)

    y_r = np.arange(len(ytd_ref))[::-1]
    vals_r = [r["tmax_rmse_1d_c"] for r in ytd_ref]
    cols_r = [
        "#8B5CF6" if "Fusion" in r["type"] else (PALETTE["ai_weather"] if r["type"] == "AI" else PALETTE["nwp"])
        for r in ytd_ref
    ]
    labels_r = [f"#{r['rank']} {r['model']}" for r in ytd_ref]

    bars_r = ax_r.barh(y_r, vals_r, height=0.60, color=cols_r, zorder=3)
    ax_r.set_xlim(0, max(vals_r) + 0.65)
    ax_r.set_yticks(y_r)
    ax_r.set_yticklabels(labels_r, fontsize=8.5, color=TEXT_DARK)
    ax_r.xaxis.grid(True, linestyle="--", alpha=0.65, color=GRID_COLOR, zorder=0)
    ax_r.set_axisbelow(True)
    for sp in ("top", "right"):
        ax_r.spines[sp].set_visible(False)
    ax_r.spines["left"].set_color(BORDER)
    ax_r.spines["bottom"].set_color(BORDER)
    ax_r.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=8.2)
    ax_r.tick_params(axis="y", length=0, pad=6)

    for i, (bar, r) in enumerate(zip(bars_r, ytd_ref)):
        ax_r.text(
            r["tmax_rmse_1d_c"] + 0.05,
            bar.get_y() + bar.get_height() / 2,
            f"{r['tmax_rmse_1d_c']:.2f}°C ({r['type']})",
            va="center",
            ha="left",
            fontsize=7.9,
            fontweight="bold" if i == 0 else "normal",
            color=TEXT_DARK,
        )

    fig.text(
        0.035,
        0.036,
        "Note: FINAL-Bench evaluates city-center local-day ERA5 reanalysis; NWB evaluates ICAO airport UTC-day NOAA METAR. Open-Meteo previous_day1 aligns all 12 NWB stations directly.",
        fontsize=8.2,
        color=TEXT_LIGHT,
        va="center",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor=BG_PAGE)
    plt.close(fig)
    print(f"Generated external comparison chart -> {out_path}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    generate_chart(root, root / "assets" / "leaderboard.png")
    generate_external_comparison_chart(root, root / "assets" / "external_benchmarks_comparison.png")
