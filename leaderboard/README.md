# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-29T07:02:34Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 24 | **0.735** | 1.710 | 1.716 | 1.498 | 0.045 | 2.629 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 24 | **0.688** | 1.837 | 1.670 | 1.640 | 0.063 | 2.854 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 24 | **0.673** | 2.108 | 2.429 | 1.892 | 0.056 | 2.794 |
| 4 | `icon_seamless` | `nwp_physics` | - | 24 | **0.668** | 1.506 | 1.767 | 1.496 | 0.049 | 2.991 |
| 5 | `persistence` | `reference_baseline` | - | 24 | **0.606** | 4.402 | 4.511 | 3.417 | 0.046 | 6.519 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
