# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-20T04:53:11Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 15 | **0.714** | 1.317 | 1.532 | 1.768 | 0.059 | 1.859 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 15 | **0.696** | 1.395 | 1.486 | 2.156 | 0.066 | 2.006 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 15 | **0.639** | 1.765 | 2.486 | 2.326 | 0.073 | 1.727 |
| 4 | `icon_seamless` | `nwp_physics` | - | 15 | **0.603** | 1.331 | 1.795 | 1.874 | 0.073 | 2.339 |
| 5 | `persistence` | `reference_baseline` | - | 15 | **0.488** | 3.905 | 4.096 | 3.830 | 0.078 | 4.008 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.429** | 1.625 | 1.667 | 2.583 | 0.059 | 0.900 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.171** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.162** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.159** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.156** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.149** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.148** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.141** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.126** | - | - | - | 0.113 | - |
