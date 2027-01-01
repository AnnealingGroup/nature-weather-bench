# Nature Weather Bench Leaderboard

Updated (UTC): `2027-01-01T07:01:30Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 27 | **0.775** | 1.510 | 1.616 | 1.555 | 0.046 | 2.027 |
| 2 | `icon_seamless` | `nwp_physics` | - | 27 | **0.747** | 1.400 | 1.918 | 1.707 | 0.047 | 1.448 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 27 | **0.714** | 2.004 | 2.244 | 2.183 | 0.058 | 2.863 |
| 4 | `persistence` | `reference_baseline` | - | 27 | **0.711** | 4.350 | 3.839 | 3.273 | 0.044 | 7.429 |
| 5 | `ecmwf_ifs025` | `nwp_physics` | - | 27 | **0.701** | 1.556 | 1.513 | 1.585 | 0.069 | 2.332 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
