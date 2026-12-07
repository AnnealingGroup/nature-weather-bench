# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-07T07:57:01Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.663** | 1.925 | 1.692 | 2.100 | 0.057 | 2.300 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 2 | **0.653** | 2.496 | 1.404 | 1.113 | 0.066 | 3.550 |
| 3 | `ensemble_mean` | `nwp_ensemble` | - | 2 | **0.652** | 2.352 | 1.393 | 1.355 | 0.070 | 3.395 |
| 4 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.650** | 2.033 | 1.200 | 1.165 | 0.087 | 3.500 |
| 5 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.641** | 2.200 | 1.942 | 1.406 | 0.066 | 2.600 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.640** | 2.633 | 1.429 | 1.238 | 0.076 | 4.100 |
| 7 | `gfs_seamless` | `nwp_physics` | - | 2 | **0.639** | 2.608 | 1.458 | 1.171 | 0.069 | 3.500 |
| 8 | `icon_seamless` | `nwp_physics` | - | 2 | **0.601** | 2.112 | 2.058 | 2.171 | 0.091 | 3.650 |
| 9 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.597** | 2.458 | 1.492 | 1.261 | 0.099 | 5.500 |
| 10 | `jma_seamless` | `nwp_physics` | - | 1 | **0.589** | 2.817 | 1.867 | 1.271 | 0.102 | 3.700 |
| 11 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.566** | 2.650 | 1.700 | 2.658 | 0.087 | 5.200 |
| 12 | `gem_seamless` | `nwp_physics` | - | 1 | **0.561** | 1.992 | 3.150 | 2.117 | 0.084 | 4.000 |
| 13 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.552** | 2.833 | 1.950 | 2.017 | 0.100 | 5.700 |
| 14 | `persistence` | `reference_baseline` | - | 2 | **0.518** | 2.679 | 2.258 | 3.371 | 0.121 | 5.250 |
