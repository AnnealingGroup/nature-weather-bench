# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-24T06:00:11Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 19 | **0.718** | 1.541 | 1.824 | 1.780 | 0.048 | 1.950 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 19 | **0.698** | 1.641 | 1.722 | 2.120 | 0.056 | 2.030 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 19 | **0.658** | 1.911 | 2.535 | 2.011 | 0.059 | 2.189 |
| 4 | `icon_seamless` | `nwp_physics` | - | 19 | **0.603** | 1.494 | 1.956 | 1.923 | 0.062 | 2.434 |
| 5 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 6 | `persistence` | `reference_baseline` | - | 19 | **0.529** | 4.050 | 4.168 | 3.937 | 0.061 | 4.697 |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
