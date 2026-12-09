# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-09T11:11:33Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ecmwf_ifs025` | `nwp_physics` | - | 4 | **0.690** | 1.950 | 1.488 | 1.288 | 0.068 | 1.725 |
| 2 | `ensemble_mean` | `nwp_ensemble` | - | 4 | **0.672** | 1.953 | 1.700 | 1.596 | 0.068 | 1.867 |
| 3 | `icon_seamless` | `nwp_physics` | - | 4 | **0.619** | 1.927 | 2.442 | 2.129 | 0.078 | 2.138 |
| 4 | `gfs_seamless` | `nwp_physics` | - | 4 | **0.616** | 2.279 | 2.152 | 2.317 | 0.082 | 1.738 |
| 5 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.528** | 1.531 | 1.152 | 0.981 | 0.069 | 2.025 |
| 6 | `persistence` | `reference_baseline` | - | 4 | **0.500** | 3.422 | 2.931 | 4.315 | 0.105 | 3.413 |
| 7 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.414** | 0.708 | 0.783 | 2.658 | 0.029 | 0.100 |
| 8 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.411** | 1.133 | 0.958 | 1.261 | 0.035 | 0.200 |
| 9 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.390** | 1.208 | 1.500 | 2.017 | 0.032 | 0.400 |
| 10 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.378** | 1.392 | 1.100 | 1.165 | 0.041 | 1.800 |
| 11 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.365** | 1.717 | 0.975 | 2.100 | 0.027 | 3.000 |
| 12 | `gem_seamless` | `nwp_physics` | - | 1 | **0.360** | 1.183 | 2.233 | 2.117 | 0.032 | 1.300 |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.355** | 2.025 | 1.292 | 1.406 | 0.044 | 2.700 |
| 14 | `jma_seamless` | `nwp_physics` | - | 1 | **0.355** | 1.775 | 1.933 | 1.271 | 0.038 | 1.600 |
