#!/usr/bin/env python3
"""Generate an Artificial Analysis-style leaderboard chart for Nature Weather Bench.

Reads `leaderboard/leaderboard.json` and writes `assets/leaderboard.png`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec
import numpy as np


DISPLAY_META: dict[str, dict[str, str]] = {
    "claude-code-deepseek-track_b": {
        "label": "Claude Code + DeepSeek",
        "short": "CC + DeepSeek (B)",
        "badge": "Track B · Agent",
        "category": "agent_b",
    },
    "ecmwf_ifs025": {
        "label": "ECMWF IFS 0.25°",
        "short": "ECMWF IFS",
        "badge": "Track B · NWP",
        "category": "nwp",
    },
    "ensemble_mean": {
        "label": "3-Model NWP Ensemble",
        "short": "NWP Ensemble",
        "badge": "Track B · NWP",
        "category": "nwp_ens",
    },
    "gfs_seamless": {
        "label": "NOAA GFS Seamless",
        "short": "NOAA GFS",
        "badge": "Track B · NWP",
        "category": "nwp",
    },
    "icon_seamless": {
        "label": "DWD ICON Seamless",
        "short": "DWD ICON",
        "badge": "Track B · NWP",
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
        "badge": "Track A · Agent",
        "category": "agent_a",
    },
}

PALETTE = {
    "agent_b": "#4F46E5",   # Indigo (Hero LLM Agent Track B)
    "nwp_ens": "#0284C7",   # Deep Sky
    "nwp": "#38BDF8",       # Sky Blue (NWP physics models)
    "base_a": "#94A3B8",    # Slate (Persistence)
    "agent_a": "#F97316",   # Orange (LLM Agent Track A)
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
        boxstyle="round,pad=0.004,rounding_size=0.012",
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

    fig = plt.figure(figsize=(14.5, 11.8), dpi=180, facecolor=BG_PAGE)

    # ── Header ───────────────────────────────────────────────────────────────
    # Pill tag
    pill = patches.FancyBboxPatch(
        (0.035, 0.942),
        0.265,
        0.026,
        boxstyle="round,pad=0.003,rounding_size=0.008",
        transform=fig.transFigure,
        facecolor="#EEF2FF",
        edgecolor="#C7D2FE",
        linewidth=0.9,
    )
    fig.patches.append(pill)
    fig.text(
        0.045,
        0.955,
        "NATURE WEATHER BENCH  ·  LIVE LEADERBOARD",
        fontsize=8.8,
        fontweight="bold",
        color="#4338CA",
        va="center",
    )

    fig.text(
        0.035,
        0.910,
        "Weather Forecasting Benchmark: LLM Agents vs. Global NWP Models",
        fontsize=18.5,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.035,
        0.884,
        f"Nature-as-Verifier Settlement  ·  Pack 2026-12-05 → 2026-12-06 UTC (12 Stations, 85 L1/L2/L3 Items)  ·  Updated {updated_utc}",
        fontsize=9.8,
        color=TEXT_MUTED,
        va="center",
    )

    # Legend in header right
    legend_items = [
        ("Track B · LLM Agent", PALETTE["agent_b"]),
        ("Track B · NWP Model", PALETTE["nwp"]),
        ("Track B · NWP Ensemble", PALETTE["nwp_ens"]),
        ("Track A · Persistence", PALETTE["base_a"]),
        ("Track A · LLM Agent", PALETTE["agent_a"]),
    ]
    lx = 0.355
    for idx, (lname, lcol) in enumerate(legend_items):
        bx = 0.035 + idx * 0.188
        by = 0.853
        fig.patches.append(
            patches.FancyBboxPatch(
                (bx, by - 0.005),
                0.012,
                0.012,
                boxstyle="round,pad=0.001,rounding_size=0.003",
                transform=fig.transFigure,
                facecolor=lcol,
                edgecolor="none",
            )
        )
        fig.text(bx + 0.018, by + 0.001, lname, fontsize=8.8, color=TEXT_MUTED, va="center")

    # ── Card Backgrounds ─────────────────────────────────────────────────────
    # Row 1: Hero Composite Score
    _draw_card(fig, (0.035, 0.560, 0.930, 0.275))
    # Row 2 Left: L1 Temperature MAE
    _draw_card(fig, (0.035, 0.285, 0.452, 0.255))
    # Row 2 Right: L2 Extreme Event Brier Score
    _draw_card(fig, (0.513, 0.285, 0.452, 0.255))
    # Row 3: Full Metric Scorecard Table
    _draw_card(fig, (0.035, 0.045, 0.930, 0.220))

    # ── Panel 1: Composite Score (Hero Bar Chart) ────────────────────────────
    fig.text(
        0.052,
        0.816,
        "Composite Weather Skill Index (Higher is Better)",
        fontsize=12.0,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.052,
        0.796,
        "Weighted normalized score: 40% Temperature MAE + 25% L2 Extreme Event Brier + 15% Precip MAE + 10% Wind MAE + 10% L3 Gradient MAE",
        fontsize=8.6,
        color=TEXT_LIGHT,
        va="center",
    )

    ax1 = fig.add_axes([0.275, 0.582, 0.655, 0.195], zorder=5)
    ax1.set_facecolor(BG_CARD)

    n = len(standings)
    y_pos = np.arange(n)[::-1]
    scores = [row["composite_score"] for row in standings]
    colors = [PALETTE[_meta(row["model"])["category"]] for row in standings]

    bars = ax1.barh(y_pos, scores, height=0.62, color=colors, edgecolor="none", zorder=3)

    ax1.set_xlim(0.0, 0.96)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(
        [f"#{i + 1}   {_meta(r['model'])['label']}" for i, r in enumerate(standings)],
        fontsize=9.8,
        fontweight="normal",
        color=TEXT_DARK,
    )
    # Highlight #1 y-tick label
    ax1.get_yticklabels()[0].set_fontweight("bold")
    ax1.get_yticklabels()[0].set_color("#312E81")

    ax1.xaxis.grid(True, linestyle="--", alpha=0.65, color=GRID_COLOR, zorder=0)
    ax1.set_axisbelow(True)
    for spine in ("top", "right"):
        ax1.spines[spine].set_visible(False)
    ax1.spines["left"].set_color(BORDER)
    ax1.spines["bottom"].set_color(BORDER)
    ax1.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=8.8)
    ax1.tick_params(axis="y", length=0, pad=10)

    for i, (bar, row) in enumerate(zip(bars, standings)):
        val = row["composite_score"]
        badge = _meta(row["model"])["badge"]
        is_top = i == 0
        ax1.text(
            val + 0.012,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}",
            va="center",
            ha="left",
            fontsize=10.0 if is_top else 9.3,
            fontweight="bold" if is_top else "normal",
            color="#312E81" if is_top else TEXT_DARK,
        )
        ax1.text(
            val + 0.070,
            bar.get_y() + bar.get_height() / 2,
            f"({badge})",
            va="center",
            ha="left",
            fontsize=8.2,
            color=TEXT_LIGHT,
        )

    # ── Panel 2 (Left): L1 Temperature MAE (Tmax & Tmin) ────────────────────
    fig.text(
        0.052,
        0.522,
        "L1 Station Temperature Error (MAE °C ↓)",
        fontsize=11.0,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.052,
        0.503,
        "Lower is better · Tmax MAE (solid) vs. Tmin MAE (light)",
        fontsize=8.4,
        color=TEXT_LIGHT,
        va="center",
    )

    ax2 = fig.add_axes([0.165, 0.308, 0.302, 0.178], zorder=5)
    ax2.set_facecolor(BG_CARD)

    tmax_vals = [r["tmax_mae_c"] for r in standings]
    tmin_vals = [r["tmin_mae_c"] for r in standings]
    h = 0.34

    ax2.barh(y_pos + h / 2, tmax_vals, height=h, color="#4F46E5", label="Tmax MAE", zorder=3)
    ax2.barh(y_pos - h / 2, tmin_vals, height=h, color="#93C5FD", label="Tmin MAE", zorder=3)

    ax2.set_xlim(0, 3.75)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([_meta(r["model"])["short"] for r in standings], fontsize=8.4, color=TEXT_DARK)
    ax2.xaxis.grid(True, linestyle="--", alpha=0.65, color=GRID_COLOR, zorder=0)
    ax2.set_axisbelow(True)
    for spine in ("top", "right"):
        ax2.spines[spine].set_visible(False)
    ax2.spines["left"].set_color(BORDER)
    ax2.spines["bottom"].set_color(BORDER)
    ax2.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=8.2)
    ax2.tick_params(axis="y", length=0, pad=6)

    for yp, tx, tn in zip(y_pos, tmax_vals, tmin_vals):
        ax2.text(tx + 0.06, yp + h / 2, f"{tx:.2f}°", va="center", ha="left", fontsize=7.6, color=TEXT_DARK, fontweight="bold")
        ax2.text(tn + 0.06, yp - h / 2, f"{tn:.2f}°", va="center", ha="left", fontsize=7.4, color=TEXT_MUTED)

    ax2.legend(loc="upper right", frameon=True, facecolor=BG_CARD, edgecolor=BORDER, fontsize=7.8)

    # ── Panel 3 (Right): L2 Extreme Event Brier Score ───────────────────────
    fig.text(
        0.530,
        0.522,
        "L2 Extreme Event Calibration (Brier Score ↓)",
        fontsize=11.0,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.530,
        0.503,
        "Lower is better · Snow, Heavy Rain (≥10mm) & Cold Snap (≥6°C drop)",
        fontsize=8.4,
        color=TEXT_LIGHT,
        va="center",
    )

    ax3 = fig.add_axes([0.642, 0.308, 0.302, 0.178], zorder=5)
    ax3.set_facecolor(BG_CARD)

    brier_vals = [r["l2_brier"] for r in standings]
    bars3 = ax3.barh(y_pos, brier_vals, height=0.58, color=colors, edgecolor="none", zorder=3)

    ax3.set_xlim(0, 0.175)
    ax3.set_yticks(y_pos)
    ax3.set_yticklabels([_meta(r["model"])["short"] for r in standings], fontsize=8.4, color=TEXT_DARK)
    ax3.xaxis.grid(True, linestyle="--", alpha=0.65, color=GRID_COLOR, zorder=0)
    ax3.set_axisbelow(True)
    for spine in ("top", "right"):
        ax3.spines[spine].set_visible(False)
    ax3.spines["left"].set_color(BORDER)
    ax3.spines["bottom"].set_color(BORDER)
    ax3.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=8.2)
    ax3.tick_params(axis="y", length=0, pad=6)

    for i, (bar, val) in enumerate(zip(bars3, brier_vals)):
        ax3.text(
            val + 0.003,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.4f}" + ("  ★ Best" if i == 0 else ""),
            va="center",
            ha="left",
            fontsize=8.0,
            fontweight="bold" if i == 0 else "normal",
            color="#312E81" if i == 0 else TEXT_DARK,
        )

    # ── Panel 4 (Bottom): Full Scorecard Table ──────────────────────────────
    fig.text(
        0.052,
        0.246,
        "Full Verified Metrics Breakdown",
        fontsize=11.0,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
    )
    fig.text(
        0.950,
        0.246,
        "Green cells indicate best performance per column",
        fontsize=8.4,
        color=TEXT_LIGHT,
        va="center",
        ha="right",
    )

    ax_tbl = fig.add_axes([0.048, 0.056, 0.904, 0.175], zorder=5)
    ax_tbl.axis("off")

    cols = [
        "Rank",
        "Model / Agent",
        "Track",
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
        cell_text.append([
            f"#{i + 1}",
            _meta(r["model"])["label"],
            "Track B" if r["track"] == "track_b" else "Track A",
            f"{r['composite_score']:.3f}",
            f"{r['tmax_mae_c']:.2f} °C",
            f"{r['tmin_mae_c']:.2f} °C",
            f"{r['precip_mae_mm']:.2f} mm",
            f"{r['wind_mae_kt']:.2f} kt",
            f"{r['l2_brier']:.4f}",
            f"{r['l3_grad_mae_c']:.2f} °C",
        ])

    col_widths = [0.055, 0.235, 0.085, 0.100, 0.092, 0.092, 0.095, 0.090, 0.082, 0.074]
    table = ax_tbl.table(
        cellText=cell_text,
        colLabels=cols,
        colWidths=col_widths,
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8.4)
    table.scale(1.0, 1.38)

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
        cell.set_linewidth(0.6)
        if row_idx == 0:
            cell.set_facecolor("#F1F5F9")
            cell.set_text_props(weight="bold", color=TEXT_DARK, fontsize=8.4)
            if col_idx == 1:
                cell.set_text_props(ha="left", weight="bold", color=TEXT_DARK, fontsize=8.4)
        else:
            r = standings[row_idx - 1]
            bg = "#FFFFFF" if row_idx % 2 == 1 else "#F8FAFC"
            fg = TEXT_DARK
            weight = "normal"

            if col_idx == 1:
                cell.set_text_props(ha="left")
                if row_idx == 1:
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
        0.035,
        0.018,
        "Source: AnnealingGroup/nature-weather-bench  ·  Ground Truth: NOAA AviationWeather METAR + Open-Meteo  ·  Agent Runner: Claude Code + DeepSeek (deepseek-flash)",
        fontsize=8.2,
        color=TEXT_LIGHT,
        va="center",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor=BG_PAGE)
    plt.close(fig)
    print(f"Generated leaderboard chart -> {out_path}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    generate_chart(root, root / "assets" / "leaderboard.png")
