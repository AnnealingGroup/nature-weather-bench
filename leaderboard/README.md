# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-28T06:13:00Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 23 | **0.724** | 1.722 | 1.665 | 1.720 | 0.052 | 2.487 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 23 | **0.683** | 1.799 | 1.595 | 1.830 | 0.067 | 2.570 |
| 3 | `icon_seamless` | `nwp_physics` | - | 23 | **0.655** | 1.478 | 1.664 | 1.616 | 0.057 | 2.746 |
| 4 | `gfs_seamless` | `nwp_physics` | - | 23 | **0.655** | 2.212 | 2.378 | 2.144 | 0.065 | 2.856 |
| 5 | `persistence` | `reference_baseline` | - | 23 | **0.587** | 4.300 | 4.341 | 3.469 | 0.053 | 6.639 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
