# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-27T05:38:08Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 22 | **0.720** | 1.578 | 1.725 | 1.777 | 0.053 | 2.745 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 22 | **0.685** | 1.675 | 1.662 | 2.032 | 0.067 | 2.612 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 22 | **0.655** | 2.031 | 2.407 | 2.109 | 0.067 | 3.231 |
| 4 | `icon_seamless` | `nwp_physics` | - | 22 | **0.645** | 1.379 | 1.809 | 1.522 | 0.059 | 2.765 |
| 5 | `persistence` | `reference_baseline` | - | 22 | **0.577** | 4.208 | 4.259 | 3.520 | 0.054 | 5.714 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
