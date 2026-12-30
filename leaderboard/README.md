# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-30T06:09:41Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 25 | **0.742** | 1.738 | 1.728 | 1.332 | 0.048 | 2.178 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 25 | **0.696** | 1.837 | 1.659 | 1.473 | 0.064 | 2.329 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 25 | **0.680** | 2.177 | 2.358 | 1.581 | 0.061 | 2.557 |
| 4 | `icon_seamless` | `nwp_physics` | - | 25 | **0.677** | 1.517 | 1.881 | 1.496 | 0.051 | 2.362 |
| 5 | `persistence` | `reference_baseline` | - | 25 | **0.617** | 4.395 | 4.427 | 3.238 | 0.047 | 7.183 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
