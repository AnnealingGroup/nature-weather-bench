# Nature Weather Bench Leaderboard

Updated (UTC): `2027-01-02T06:04:55Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 28 | **0.720** | 1.678 | 1.921 | 1.882 | 0.051 | 2.472 |
| 2 | `icon_seamless` | `nwp_physics` | - | 28 | **0.666** | 1.333 | 2.114 | 1.871 | 0.054 | 1.592 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 28 | **0.665** | 2.157 | 2.503 | 2.196 | 0.061 | 3.002 |
| 4 | `ecmwf_ifs025` | `nwp_physics` | - | 28 | **0.664** | 1.815 | 1.839 | 2.142 | 0.071 | 2.653 |
| 5 | `persistence` | `reference_baseline` | - | 28 | **0.643** | 4.301 | 4.155 | 3.156 | 0.051 | 7.497 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
