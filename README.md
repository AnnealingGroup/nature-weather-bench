# Nature Weather Bench (`nature-weather-bench`)

> **Daily dynamically updated, multi-granularity, station-verified Nature-as-Verifier weather benchmark for tool-using LLM Agents.**

## Live Unified Leaderboard

![Nature Weather Bench Leaderboard](assets/leaderboard.png)

*14 models verified on the exact same 12 ICAO stations & `2026-12-05 → 2026-12-06` UTC window against NOAA AviationWeather METAR & Open-Meteo observations ([full standings & tool telemetry](leaderboard/README.md) · sync external baselines via `scripts/sync_external_benchmarks.py` · regenerate charts via `scripts/generate_leaderboard_chart.py`).*

## External Public Benchmark Alignment

![External Public Benchmark Comparison](assets/external_benchmarks_comparison.png)

We audited major public weather & forecasting leaderboards for **"same station/city, same target date (`2026-12-06`), same continuous physical targets"** comparability (full machine-readable audit in [external_benchmarks/public_benchmarks_sync.json](external_benchmarks/public_benchmarks_sync.json)):

| Public Benchmark / Source | Alignment Status | Overlap & Key Findings |
| --- | :---: | --- |
| **Open-Meteo Previous Runs API** (`previous_day1` archived T+1) | **Full (12/12 stations)** | Synced 8 operational AI & national NWP models (`ECMWF AIFS 0.25° AI`, `NOAA AIGFS 0.25° AI`, `UKMO Unified Model`, `ECMWF IFS 9km`, `JMA GSM`, `Météo-France ARPEGE`, `CMA GRAPES Global`, `ECCC GEM`) into the unified 14-model leaderboard above. `Claude Code + DeepSeek (Tools)` ranks **#2 overall (0.756)** just behind `ECMWF IFS 0.25°` (0.761), and achieves **#1 across all 14 models** on **Tmin MAE (1.57°C)**, **Wind MAE (1.44 kt)**, and **L2 Extreme Event Brier (0.0338)**. |
| **[FINAL-Bench Weather Leaderboard](https://huggingface.co/spaces/FINAL-Bench/Weather-Model-Leaderboard)** (Hugging Face) | **Partial (5/12 cities)** | Shares 5 cities (`Beijing/ZBAA`, `New York/KJFK`, `Chicago/KORD`, `Madrid/LEMD`, `Johannesburg/FAOR`) on `2026-12-06`. Across those 5 overlapping cities vs. NWB METAR, `Claude Code + DeepSeek (Tools)` achieves **2.92°C Tmax MAE (#1)**, ahead of FINAL-Bench `JMA GSM` (2.96°C), `ICON` (3.22°C), `NOAA AIGFS` (3.34°C), `ECMWF AIFS` (3.50°C), `ECMWF IFS` (3.84°C), and `GFS` (4.30°C). Note: FINAL-Bench uses city-center local-day ERA5 reanalysis (and does not export daily `Darwin-Prediction-Weather` forecasts in `outlook.json`, so its 2026 YTD 24-city RMSE `0.84°C` is shown as reference). |
| **WeatherBench 2** (Google Research) | **Not alignable** | Offline historical gridded benchmark (`0.25°`/`1.5°` global fields) anchored on **2020 ERA5 reanalysis**; no live `2026-12-06` station point forecasts. |
| **Operational WeatherBench** (Brightband / WBX) | **Not alignable** | Live daily gridded scoring against ECMWF IFS operational analysis; does not publish ICAO airport METAR point forecasts for our 12 stations. |
| **Kalshi (`KXHIGH*`) & Polymarket Weather** | **Not alignable** | Binary °F temperature-bucket contracts settled via US NWS Daily Climate Reports (e.g., Central Park / Midway / Miami) in local time, covering only a handful of US cities (no China/Europe/Asia/Southern Hemisphere coverage) and API-restricted from this host. |
| **Prophet Arena & ForecastBench (FRI)** | **Not alignable** | General-purpose LLM event forecasting benchmarks (Brier Score / simulated market PnL over bi-weekly or Kalshi binary questions); no daily continuous station-level Tmax/Tmin/precip/wind/snow forecasts aligned to `2026-12-06`. |

## Unified Benchmark Design & Tool Policy

Existing weather benchmarks either evaluate gridded NWP/AI weather models against delayed ERA5 reanalysis (e.g., WeatherBench 2, FINAL-Bench) or focus on static QA / macro prediction markets (e.g., WeatherQA, ForecastBench). **Nature Weather Bench** evaluates **tool-using LLM Agents** head-to-head against global NWP & AI weather models on one consistent task:

- **One Consistent Task, One Unified Leaderboard**: Every model and agent is evaluated on the exact same daily station pack (`packs/YYYY-MM-DD/pack.json`: station metadata, past-72h NOAA METAR observations, and multi-model NWP guidance from `ECMWF IFS`, `NOAA GFS`, `DWD ICON`). `Persistence` is retained as the standard meteorological reference floor (`category: reference_baseline`).
- **Full Tool Usage Enabled & Audited**: Agents run with full tool access (`--tools default`: Bash, Python 3, file I/O, and live public weather APIs/WebFetch in forward mode). Every tool invocation is logged to `trajectories/YYYY-MM-DD/<model>.trace.json` and summarized under `agent_telemetry` in the submission JSON. For already-matured retrospective packs, network access is automatically disabled and audited (`network_api_calls == 0`) to guarantee zero future-data leakage.
- **Anti-Contamination by Design**: Daily UTC Git-committed question packs lock prediction cutoffs with cryptographic timestamps before nature resolves.
- **Nature-as-Verifier**: Automatic settlement directly against real-world **NOAA AviationWeather METAR** station observations (capturing local extremes and sudden snowfall/storm `wxString` codes such as `ZBAA -SN`), cross-checked with **Open-Meteo** actuals for precipitation and T+7 horizons.
- **Multi-Granularity Targets**:
  - **L1 (Station Point)**: T+1 / T+3 / T+7 `tmax_c`, `tmin_c`, `precip_mm`, `max_wind_kt` (MAE / RMSE).
  - **L2 (Extreme & Sudden Events)**: Calibrated probabilities for `snow_prob`, `heavy_rain_prob` (`>= 10 mm`), and `cold_snap_prob` (`>= 6 °C` Tmax drop) (Brier Score).
  - **L3 (Regional Gradients)**: Cross-station thermal gradients `delta_tmax_c` (MAE).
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
│   ├── run_claude_deepseek_baseline.py  # Full-tool Claude Code + DeepSeek agent runner
│   ├── sync_external_benchmarks.py      # Sync Open-Meteo Previous Runs + FINAL-Bench snapshots
│   └── generate_leaderboard_chart.py    # Artificial Analysis-style leaderboard chart generator
├── assets/
│   ├── leaderboard.png                  # Rendered 14-model unified leaderboard chart
│   └── external_benchmarks_comparison.png # FINAL-Bench 5-city overlap & 2026 YTD reference
├── external_benchmarks/
│   └── public_benchmarks_sync.json      # Machine-readable cross-benchmark alignment & audit
├── trajectories/                     # Full auditable agent tool-call traces per pack date
├── tasks/
│   └── weather-forecast-eval-v1/     # Harbor-compatible evaluation task (Oracle + Nop verified)
├── packs/                            # Daily timestamp-locked benchmark packs
├── submissions/                      # NWP, AI Weather & LLM Agent predictions per pack date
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

# Run full-tool Claude Code + DeepSeek agent (auto-selects live vs. retrospective anti-leakage mode)
python3 scripts/run_claude_deepseek_baseline.py \
  --pack packs/2026-12-06/pack.json \
  --out submissions/2026-12-06/claude-code-deepseek-agent.json
```

See [leaderboard/README.md](leaderboard/README.md) for current verified standings and agent tool-usage telemetry.
