# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-19T05:02:50Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 14 | **0.720** | 1.304 | 1.564 | 1.744 | 0.057 | 1.653 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 14 | **0.707** | 1.366 | 1.543 | 2.013 | 0.065 | 1.619 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 14 | **0.643** | 1.797 | 2.437 | 2.314 | 0.068 | 1.885 |
| 4 | `icon_seamless` | `nwp_physics` | - | 14 | **0.610** | 1.357 | 1.893 | 1.979 | 0.072 | 2.018 |
| 5 | `persistence` | `reference_baseline` | - | 14 | **0.494** | 3.915 | 3.911 | 4.006 | 0.078 | 3.591 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.438** | 1.525 | 1.358 | 1.621 | 0.065 | 1.050 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.171** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.162** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.159** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.156** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.149** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.148** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.141** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.126** | - | - | - | 0.113 | - |
