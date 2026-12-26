# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-26T05:48:12Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 21 | **0.714** | 1.654 | 1.772 | 1.747 | 0.053 | 2.354 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 21 | **0.682** | 1.769 | 1.623 | 2.107 | 0.065 | 2.352 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 21 | **0.645** | 2.132 | 2.513 | 2.056 | 0.067 | 2.749 |
| 4 | `icon_seamless` | `nwp_physics` | - | 21 | **0.631** | 1.540 | 1.776 | 1.636 | 0.062 | 2.409 |
| 5 | `persistence` | `reference_baseline` | - | 21 | **0.560** | 4.160 | 4.159 | 3.791 | 0.063 | 4.945 |
| 6 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.553** | - | - | - | 0.054 | - |
| 7 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.248** | - | - | - | 0.064 | - |
| 8 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.235** | - | - | - | 0.074 | - |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.231** | - | - | - | 0.077 | - |
| 10 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.227** | - | - | - | 0.080 | - |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.217** | - | - | - | 0.087 | - |
| 12 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.215** | - | - | - | 0.089 | - |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.205** | - | - | - | 0.096 | - |
| 14 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.182** | - | - | - | 0.113 | - |
