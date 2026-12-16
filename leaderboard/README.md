# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-16T11:46:00Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ensemble_mean` | `nwp_ensemble` | - | 11 | **0.745** | 1.220 | 1.466 | 1.568 | 0.051 | 1.232 |
| 2 | `ecmwf_ifs025` | `nwp_physics` | - | 11 | **0.730** | 1.287 | 1.350 | 1.942 | 0.061 | 1.226 |
| 3 | `gfs_seamless` | `nwp_physics` | - | 11 | **0.668** | 1.670 | 2.282 | 2.079 | 0.061 | 1.636 |
| 4 | `icon_seamless` | `nwp_physics` | - | 11 | **0.643** | 1.229 | 1.981 | 2.078 | 0.066 | 1.715 |
| 5 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.488** | 1.297 | 1.096 | 1.174 | 0.040 | 2.000 |
| 6 | `persistence` | `reference_baseline` | - | 11 | **0.475** | 4.124 | 3.615 | 4.119 | 0.092 | 4.475 |
| 7 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.283** | 0.708 | 0.783 | 2.658 | 0.006 | 0.100 |
| 8 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.279** | 1.133 | 0.958 | 1.261 | 0.019 | 0.200 |
| 9 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.268** | 1.208 | 1.500 | 2.017 | 0.009 | 0.400 |
| 10 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.254** | 1.392 | 1.100 | 1.165 | 0.033 | 1.800 |
| 11 | `gem_seamless` | `nwp_physics` | - | 1 | **0.248** | 1.183 | 2.233 | 2.117 | 0.008 | 1.300 |
| 12 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.241** | 1.717 | 0.975 | 2.100 | 0.034 | 3.000 |
| 13 | `jma_seamless` | `nwp_physics` | - | 1 | **0.241** | 1.775 | 1.933 | 1.271 | 0.027 | 1.600 |
| 14 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.239** | 2.025 | 1.292 | 1.406 | 0.037 | 2.700 |
