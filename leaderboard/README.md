# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-22T06:42:57Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 17 | **0.724** | 1.575 | 1.626 | 1.556 | 0.044 | 1.770 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 17 | **0.707** | 1.657 | 1.545 | 1.848 | 0.054 | 1.929 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 17 | **0.655** | 1.988 | 2.493 | 1.975 | 0.055 | 1.888 |
| 4 | `icon_seamless` | `nwp_physics` | - | 17 | **0.611** | 1.601 | 1.756 | 1.529 | 0.055 | 2.092 |
| 5 | `persistence` | `reference_baseline` | - | 17 | **0.508** | 3.928 | 4.019 | 3.652 | 0.060 | 4.337 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.429** | 1.625 | 1.667 | 2.583 | 0.059 | 0.900 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.171** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.162** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.159** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.156** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.149** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.148** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.141** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.126** | - | - | - | 0.113 | - |
