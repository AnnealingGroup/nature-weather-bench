# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-31T06:08:59Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 26 | **0.744** | 1.578 | 1.730 | 1.544 | 0.046 | 2.127 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 26 | **0.692** | 1.718 | 1.735 | 1.659 | 0.063 | 2.589 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 26 | **0.686** | 2.017 | 2.262 | 1.977 | 0.059 | 2.294 |
| 4 | `icon_seamless` | `nwp_physics` | - | 26 | **0.680** | 1.350 | 1.949 | 1.566 | 0.050 | 2.146 |
| 5 | `persistence` | `reference_baseline` | - | 26 | **0.625** | 4.513 | 4.194 | 3.311 | 0.045 | 7.665 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
