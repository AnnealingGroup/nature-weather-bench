# Nature Weather Bench (`nature-weather-bench`)

> **Daily dynamically updated, multi-granularity, station-verified Nature-as-Verifier weather benchmark for LLM Agents.**

## Live Leaderboard

![Nature Weather Bench Leaderboard](assets/leaderboard.png)

*Verified against real-world NOAA AviationWeather METAR & Open-Meteo observations ([full standings & history](leaderboard/README.md) · regenerate via `scripts/generate_leaderboard_chart.py`).*

## Why Nature Weather Bench?

Existing weather benchmarks either evaluate gridded NWP/AI weather models against delayed ERA5 reanalysis (e.g., WeatherBench 2, FINAL-Bench) or focus on static QA / macro prediction markets (e.g., WeatherQA, ForecastBench). **Nature Weather Bench** fills the gap specifically for **LLM & Agentic forecasting systems**:

- **Anti-Contamination by Design**: Daily UTC Git-committed question packs (`packs/YYYY-MM-DD/`) lock prediction cutoffs with cryptographic timestamps before nature resolves.
- **Nature-as-Verifier**: Automatic settlement directly against real-world **NOAA AviationWeather METAR** station observations (capturing local extremes and sudden snowfall/storm `wxString` codes such as `ZBAA -SN`), cross-checked with **Open-Meteo** actuals for precipitation and T+7 horizons.
- **Multi-Granularity Tasks**:
  - **L1 (Station Point)**: T+1 / T+3 / T+7 `tmax_c`, `tmin_c`, `precip_mm`, `max_wind_kt` (MAE / RMSE).
  - **L2 (Extreme & Sudden Events)**: Calibrated probabilities for `snow_prob`, `heavy_rain_prob` (`>= 10 mm`), and `cold_snap_prob` (`>= 6 °C` Tmax drop) (Brier Score).
  - **L3 (Regional Gradients)**: Cross-station thermal gradients `delta_tmax_c` (MAE).
- **Two Tracks**:
  - **Track A (Pure Observation Reasoning)**: Only past-72h METAR/station observations + station metadata (no NWP guidance).
  - **Track B (Multi-Source Fusion Agent)**: Past-72h METAR + multi-model NWP guidance (`ECMWF IFS`, `NOAA GFS`, `DWD ICON`) — testing whether an agent can synthesize model divergence and local station bias to beat strong NWP baselines.
- **Harbor + Meta-Validator CI/CD**: Ships Harbor-compatible task(s) under `tasks/` validated automatically via `AnnealingGroup/meta-validator@v1` (L1 Static Preflight + L2a Docker Build + L2b Harbor Oracle + L2c Harbor Nop).

## Repository Layout

```text
.
├── .github/workflows/
│   ├── ci.yml                        # Python unit tests + AnnealingGroup/meta-validator@v1
│   └── daily-pack-and-settle.yml     # Daily UTC 00:15 pack lock + METAR settlement + leaderboard
├── harbor.yaml                       # Meta-validator task settings
├── src/nature_weather_bench/
│   ├── stations.py                   # 40 stratified stations (10 China + 30 Global)
│   ├── fetcher.py                    # Stdlib NOAA METAR + Open-Meteo multi-model client
│   ├── pack.py                       # Pack generator, NWP baselines, Nature settler, leaderboard
│   ├── scoring.py                    # L1/L2/L3 + Composite scoring engine
│   └── cli.py                        # `nwb` CLI (`generate`, `settle`, `score`, `leaderboard`)
├── scripts/
│   ├── run_claude_deepseek_baseline.py  # Claude Code + DeepSeek agent baseline runner
│   └── generate_leaderboard_chart.py    # Artificial Analysis-style leaderboard chart generator
├── assets/
│   └── leaderboard.png                  # Rendered leaderboard overview chart
├── tasks/
│   └── weather-forecast-eval-v1/     # Harbor-compatible evaluation task (Oracle + Nop verified)
├── packs/                            # Daily timestamp-locked benchmark packs
├── submissions/                      # NWP & LLM Agent predictions per pack date
├── settlements/                      # Real-world NOAA METAR + Open-Meteo ground truth & scores
└── leaderboard/                      # Auto-updated standings (leaderboard.json & README.md)
```

## Quickstart

```bash
# Run unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v

# Generate today's daily pack + deterministic NWP baselines
PYTHONPATH=src python3 -m nature_weather_bench.cli generate --date $(date -u +%Y-%m-%d) --root .

# Settle matured packs against real NOAA METAR + Open-Meteo observations
PYTHONPATH=src python3 -m nature_weather_bench.cli settle --root .

# Run Claude Code + DeepSeek baseline (Track A or Track B)
python3 scripts/run_claude_deepseek_baseline.py \
  --pack packs/2026-12-05/pack.json \
  --track track_b \
  --out submissions/2026-12-05/claude-code-deepseek-track_b.json
```

See [leaderboard/README.md](leaderboard/README.md) for current verified standings.
