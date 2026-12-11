# Nature Weather Bench Leaderboard

Updated (UTC): `2026-12-11T14:57:36Z`

Unified task: all models and tool-enabled agents are evaluated on the exact same daily station packs (L1 station point, L2 extreme event probabilities, L3 cross-station thermal gradients) against real-world NOAA METAR & Open-Meteo observations.

| Rank | Model / Agent | Category | Tool Usage | Packs | Composite ↑ | Tmax MAE (°C) ↓ | Tmin MAE (°C) ↓ | Precip MAE (mm) ↓ | L2 Brier ↓ | L3 Grad MAE (°C) ↓ |
| :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ecmwf_ifs025` | `nwp_physics` | - | 6 | **0.707** | 1.409 | 1.644 | 1.984 | 0.061 | 2.275 |
| 2 | `ensemble_mean` | `nwp_ensemble` | - | 6 | **0.703** | 1.333 | 1.899 | 1.707 | 0.058 | 2.407 |
| 3 | `icon_seamless` | `nwp_physics` | - | 6 | **0.635** | 1.450 | 2.569 | 2.498 | 0.071 | 2.942 |
| 4 | `gfs_seamless` | `nwp_physics` | - | 6 | **0.635** | 1.718 | 2.647 | 2.589 | 0.068 | 2.496 |
| 5 | `claude-code-deepseek-agent` | `llm_agent` | 21 calls (Bash:21) | 2 | **0.556** | 1.262 | 0.975 | 0.958 | 0.053 | 2.200 |
| 6 | `persistence` | `reference_baseline` | - | 6 | **0.457** | 4.328 | 3.842 | 4.367 | 0.099 | 4.767 |
| 7 | `ecmwf_ifs` | `nwp_physics` | - | 1 | **0.414** | 0.708 | 0.783 | 2.658 | 0.029 | 0.100 |
| 8 | `ecmwf_aifs025_single` | `ai_weather` | - | 1 | **0.411** | 1.133 | 0.958 | 1.261 | 0.035 | 0.200 |
| 9 | `ukmo_seamless` | `nwp_physics` | - | 1 | **0.390** | 1.208 | 1.500 | 2.017 | 0.032 | 0.400 |
| 10 | `ncep_aigfs025` | `ai_weather` | - | 1 | **0.378** | 1.392 | 1.100 | 1.165 | 0.041 | 1.800 |
| 11 | `meteofrance_seamless` | `nwp_physics` | - | 1 | **0.365** | 1.717 | 0.975 | 2.100 | 0.027 | 3.000 |
| 12 | `gem_seamless` | `nwp_physics` | - | 1 | **0.360** | 1.183 | 2.233 | 2.117 | 0.032 | 1.300 |
| 13 | `cma_grapes_global` | `nwp_physics` | - | 1 | **0.355** | 2.025 | 1.292 | 1.406 | 0.044 | 2.700 |
| 14 | `jma_seamless` | `nwp_physics` | - | 1 | **0.355** | 1.775 | 1.933 | 1.271 | 0.038 | 1.600 |
