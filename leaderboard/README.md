# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-21T05:29:13Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 16 | **0.730** | 1.371 | 1.540 | 1.583 | 0.045 | 1.726 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 16 | **0.714** | 1.417 | 1.429 | 1.979 | 0.055 | 1.792 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 16 | **0.658** | 1.837 | 2.492 | 2.053 | 0.058 | 1.668 |
| 4 | `icon_seamless` | `nwp_physics` | - | 16 | **0.612** | 1.331 | 1.737 | 1.627 | 0.055 | 2.196 |
| 5 | `persistence` | `reference_baseline` | - | 16 | **0.497** | 3.915 | 4.046 | 3.883 | 0.065 | 4.353 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.429** | 1.625 | 1.667 | 2.583 | 0.059 | 0.900 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.171** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.162** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.159** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.156** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.149** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.148** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.141** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.126** | - | - | - | 0.113 | - |
