# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-23T05:56:19Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 18 | **0.718** | 1.554 | 1.687 | 1.645 | 0.046 | 2.130 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 18 | **0.708** | 1.633 | 1.551 | 1.899 | 0.053 | 2.135 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 18 | **0.653** | 1.974 | 2.505 | 1.981 | 0.057 | 2.501 |
| 4 | `icon_seamless` | `nwp_physics` | - | 18 | **0.602** | 1.483 | 1.751 | 1.780 | 0.061 | 2.108 |
| 5 | `persistence` | `reference_baseline` | - | 18 | **0.528** | 4.044 | 3.949 | 3.515 | 0.060 | 3.973 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.465** | 1.625 | 1.667 | 2.583 | 0.059 | 0.900 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
