# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-13T13:19:02Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 8 | **0.731** | 1.298 | 1.791 | 1.530 | 0.044 | 1.315 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 8 | **0.708** | 1.404 | 1.628 | 2.143 | 0.055 | 1.801 |
| 3 | `icon_seamless` | `nwp_physics` | - | 8 | **0.677** | 1.328 | 2.174 | 1.895 | 0.051 | 1.488 |
| 4 | `gfs_seamless` | `nwp_physics` | - | 8 | **0.665** | 1.742 | 2.352 | 2.251 | 0.056 | 1.387 |
| 5 | `persistence` | `reference_baseline` | - | 8 | **0.517** | 3.705 | 3.345 | 3.999 | 0.071 | 3.570 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.475** | 1.490 | 1.178 | 1.122 | 0.053 | 1.933 |
| 7 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.276** | 0.708 | 0.783 | 2.658 | 0.029 | 0.100 |
| 8 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.274** | 1.133 | 0.958 | 1.261 | 0.035 | 0.200 |
| 9 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.260** | 1.208 | 1.500 | 2.017 | 0.032 | 0.400 |
| 10 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.252** | 1.392 | 1.100 | 1.165 | 0.041 | 1.800 |
| 11 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.244** | 1.717 | 0.975 | 2.100 | 0.027 | 3.000 |
| 12 | `gem_seamless` | `nwp_physics` | - | 1 | **0.240** | 1.183 | 2.233 | 2.117 | 0.032 | 1.300 |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.237** | 2.025 | 1.292 | 1.406 | 0.044 | 2.700 |
| 14 | `jma_seamless` | `nwp_physics` | - | 1 | **0.237** | 1.775 | 1.933 | 1.271 | 0.038 | 1.600 |
