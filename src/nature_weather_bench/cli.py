"""CLI entry point for Nature Weather Bench (`nwb`)."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .pack import generate_daily_pack, rebuild_leaderboard, settle_pack
from .scoring import score_submission


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="nwb", description="Nature Weather Bench CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gen = sub.add_parser("generate", help="Generate daily timestamp-locked pack + NWP baselines")
    p_gen.add_argument(
        "--date",
        default=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        help="Pack UTC date (YYYY-MM-DD)",
    )
    p_gen.add_argument("--root", default=".", help="Repository root directory")
    p_gen.add_argument("--n-china", type=int, default=4)
    p_gen.add_argument("--n-global", type=int, default=8)

    p_settle = sub.add_parser("settle", help="Settle matured pack(s) with real NOAA METAR + Open-Meteo actuals")
    p_settle.add_argument("--date", default="", help="Specific pack date (if empty, settles all matured packs)")
    p_settle.add_argument("--as-of", default="", help="Override UTC reference date (YYYY-MM-DD)")
    p_settle.add_argument("--root", default=".", help="Repository root directory")

    p_score = sub.add_parser("score", help="Score a single prediction JSON against a ground_truth JSON")
    p_score.add_argument("--prediction", required=True)
    p_score.add_argument("--ground-truth", required=True)

    p_lb = sub.add_parser("leaderboard", help="Rebuild leaderboard from settled packs")
    p_lb.add_argument("--root", default=".")

    args = parser.parse_args(argv)

    if args.cmd == "generate":
        root = Path(args.root).resolve()
        pack, baselines = generate_daily_pack(
            args.date, root, n_china=args.n_china, n_global=args.n_global
        )
        print(
            json.dumps(
                {
                    "pack_date": pack["pack_date"],
                    "stations": list(pack["stations"].keys()),
                    "target_dates": pack["target_dates"],
                    "baselines": [b["model"] for b in baselines],
                },
                indent=2,
            )
        )
        return 0

    if args.cmd == "settle":
        root = Path(args.root).resolve()
        packs_dir = root / "packs"
        targets = (
            [packs_dir / args.date / "pack.json"]
            if args.date
            else sorted(packs_dir.glob("*/pack.json"))
        )
        settled = []
        for p in targets:
            if not p.is_file():
                continue
            res = settle_pack(p, root, as_of_date=args.as_of or None)
            if res is not None:
                settled.append(
                    {
                        "pack_date": res["ground_truth"]["pack_date"],
                        "matured_dates": res["ground_truth"]["matured_dates"],
                        "models_scored": len(res["scores"]),
                    }
                )
        print(json.dumps({"settled": settled}, indent=2))
        return 0

    if args.cmd == "score":
        pred = json.loads(Path(args.prediction).read_text(encoding="utf-8"))
        gt = json.loads(Path(args.ground_truth).read_text(encoding="utf-8"))
        print(json.dumps(score_submission(pred, gt), indent=2))
        return 0

    if args.cmd == "leaderboard":
        rebuild_leaderboard(Path(args.root).resolve())
        print("Leaderboard rebuilt.")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
