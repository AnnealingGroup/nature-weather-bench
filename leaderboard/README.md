# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-18T05:13:06Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 13 | **0.717** | 1.381 | 1.581 | 1.600 | 0.059 | 1.662 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 13 | **0.709** | 1.418 | 1.482 | 1.939 | 0.067 | 1.499 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 13 | **0.637** | 1.884 | 2.458 | 2.165 | 0.071 | 2.113 |
| 4 | `icon_seamless` | `nwp_physics` | - | 13 | **0.617** | 1.338 | 1.972 | 1.811 | 0.072 | 1.827 |
| 5 | `persistence` | `reference_baseline` | - | 13 | **0.495** | 3.791 | 3.722 | 3.853 | 0.082 | 3.776 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.419** | 1.525 | 1.358 | 1.621 | 0.065 | 1.050 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.130** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.123** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.121** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.119** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.114** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.113** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.108** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.096** | - | - | - | 0.113 | - |
