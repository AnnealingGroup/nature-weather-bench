# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-06T05:39:44Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ecmwf_ifs025` | `nwp_physics` | - | 1 | **0.761** | 2.117 | 1.758 | 0.000 | 0.058 | 0.000 |
| 2 | `claude-code-deepseek-agent` | `llm_agent` | 17 calls (Bash:17) | 1 | **0.756** | 1.917 | 1.575 | 0.325 | 0.034 | 1.900 |
| 3 | `ensemble_mean` | `nwp_ensemble` | - | 1 | **0.750** | 1.923 | 1.622 | 0.333 | 0.060 | 0.330 |
| 4 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.732** | 2.050 | 2.167 | 1.333 | 0.041 | 0.000 |
| 5 | `gfs_seamless` | `nwp_physics` | - | 1 | **0.721** | 2.017 | 1.933 | 0.592 | 0.068 | 0.100 |
| 6 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.713** | 1.875 | 1.725 | 1.442 | 0.066 | 0.200 |
| 7 | `icon_seamless` | `nwp_physics` | - | 1 | **0.708** | 1.867 | 1.775 | 0.992 | 0.059 | 1.100 |
| 8 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.706** | 2.083 | 1.700 | 1.975 | 0.053 | 0.500 |
| 9 | `jma_seamless` | `nwp_physics` | - | 1 | **0.673** | 2.100 | 2.550 | 0.726 | 0.045 | 2.000 |
| 10 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.638** | 2.150 | 2.200 | 1.278 | 0.078 | 2.200 |
| 11 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.626** | 2.492 | 1.975 | 1.567 | 0.072 | 3.400 |
| 12 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.619** | 2.567 | 3.008 | 0.973 | 0.062 | 3.100 |
| 13 | `gem_seamless` | `nwp_physics` | - | 1 | **0.608** | 2.608 | 3.767 | 1.667 | 0.059 | 1.700 |
| 14 | `persistence` | `reference_baseline` | - | 1 | **0.548** | 2.825 | 2.458 | 3.725 | 0.099 | 2.600 |
