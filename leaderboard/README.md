# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-15T19:31:49Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 10 | **0.762** | 1.029 | 1.318 | 1.410 | 0.048 | 1.308 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 10 | **0.752** | 1.083 | 1.087 | 1.875 | 0.056 | 1.538 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 10 | **0.680** | 1.455 | 2.270 | 1.919 | 0.059 | 1.358 |
| 4 | `icon_seamless` | `nwp_physics` | - | 10 | **0.673** | 1.071 | 1.891 | 1.807 | 0.059 | 1.537 |
| 5 | `persistence` | `reference_baseline` | - | 10 | **0.507** | 3.713 | 3.466 | 4.030 | 0.080 | 3.651 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.483** | 1.297 | 1.096 | 1.174 | 0.053 | 2.000 |
| 7 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.276** | 0.708 | 0.783 | 2.658 | 0.029 | 0.100 |
| 8 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.274** | 1.133 | 0.958 | 1.261 | 0.035 | 0.200 |
| 9 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.260** | 1.208 | 1.500 | 2.017 | 0.032 | 0.400 |
| 10 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.252** | 1.392 | 1.100 | 1.165 | 0.041 | 1.800 |
| 11 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.244** | 1.717 | 0.975 | 2.100 | 0.027 | 3.000 |
| 12 | `gem_seamless` | `nwp_physics` | - | 1 | **0.240** | 1.183 | 2.233 | 2.117 | 0.032 | 1.300 |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.237** | 2.025 | 1.292 | 1.406 | 0.044 | 2.700 |
| 14 | `jma_seamless` | `nwp_physics` | - | 1 | **0.237** | 1.775 | 1.933 | 1.271 | 0.038 | 1.600 |
