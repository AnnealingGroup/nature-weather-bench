# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-25T05:57:06Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 20 | **0.701** | 1.701 | 1.803 | 1.799 | 0.055 | 2.546 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 20 | **0.674** | 1.811 | 1.717 | 2.169 | 0.065 | 2.546 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 20 | **0.642** | 2.135 | 2.541 | 2.005 | 0.066 | 2.788 |
| 4 | `icon_seamless` | `nwp_physics` | - | 20 | **0.605** | 1.542 | 1.912 | 1.693 | 0.066 | 2.845 |
| 5 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 6 | `persistence` | `reference_baseline` | - | 20 | **0.532** | 4.332 | 4.079 | 3.881 | 0.066 | 5.333 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
