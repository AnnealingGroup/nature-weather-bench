# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-17T05:46:34Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 12 | **0.724** | 1.445 | 1.440 | 1.770 | 0.057 | 1.262 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 12 | **0.708** | 1.525 | 1.236 | 2.117 | 0.068 | 1.452 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 12 | **0.650** | 1.833 | 2.343 | 2.302 | 0.066 | 1.673 |
| 4 | `icon_seamless` | `nwp_physics` | - | 12 | **0.630** | 1.444 | 1.872 | 2.107 | 0.070 | 1.238 |
| 5 | `persistence` | `reference_baseline` | - | 12 | **0.471** | 4.020 | 3.805 | 4.271 | 0.091 | 4.198 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.416** | 1.486 | 1.183 | 1.722 | 0.066 | 1.700 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.130** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.123** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.121** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.119** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.114** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.113** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.108** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.096** | - | - | - | 0.113 | - |
