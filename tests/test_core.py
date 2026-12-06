"""Unit tests for Nature Weather Bench core engine."""

from __future__ import annotations

import unittest

from nature_weather_bench.fetcher import summarize_metar_daily
from nature_weather_bench.pack import build_deterministic_baselines
from nature_weather_bench.scoring import score_submission
from nature_weather_bench.stations import STATIONS, sample_stations_for_date


class TestStations(unittest.TestCase):
    def test_registry_size_and_uniqueness(self) -> None:
        self.assertEqual(len(STATIONS), 40)
        icaos = [s.icao for s in STATIONS]
        self.assertEqual(len(icaos), len(set(icaos)))
        self.assertEqual(sum(1 for s in STATIONS if s.region == "china"), 10)

    def test_deterministic_stratified_sampling(self) -> None:
        s1 = sample_stations_for_date("2026-12-06", n_china=4, n_global=8)
        s2 = sample_stations_for_date("2026-12-06", n_china=4, n_global=8)
        s3 = sample_stations_for_date("2026-12-07", n_china=4, n_global=8)
        self.assertEqual([s.icao for s in s1], [s.icao for s in s2])
        self.assertEqual(len(s1), 12)
        self.assertEqual(sum(1 for s in s1 if s.region == "china"), 4)
        self.assertIn("ZBAA", [s.icao for s in s1])
        self.assertNotEqual([s.icao for s in s1], [s.icao for s in s3])


class TestMetarSummary(unittest.TestCase):
    def test_summarize_metar_snow_detection(self) -> None:
        rows = [
            {"time_utc": "2026-12-06T03:00:00Z", "temp_c": -2.0, "wspd_kt": 6, "wx": "", "raw": "METAR ZBAA 060300Z"},
            {"time_utc": "2026-12-06T05:00:00Z", "temp_c": -1.0, "wspd_kt": 8, "wx": "-SN", "raw": "METAR ZBAA 060500Z -SN"},
        ]
        daily = summarize_metar_daily(rows)
        self.assertIn("2026-12-06", daily)
        self.assertEqual(daily["2026-12-06"]["tmax_c"], -1.0)
        self.assertEqual(daily["2026-12-06"]["tmin_c"], -2.0)
        self.assertTrue(daily["2026-12-06"]["snow_observed"])
        self.assertFalse(daily["2026-12-06"]["rain_observed"])

    def test_summarize_metar_no_false_positive_from_icao_raw(self) -> None:
        # ZGSZ contains "GS" in its ICAO code; must NOT trigger snow_observed when wx is empty.
        rows = [
            {"time_utc": "2026-12-06T04:00:00Z", "temp_c": 28.0, "wspd_kt": 10, "wx": "", "raw": "METAR ZGSZ 060400Z 11010KT CAVOK 28/18 Q1016 NOSIG"},
        ]
        daily = summarize_metar_daily(rows)
        self.assertFalse(daily["2026-12-06"]["snow_observed"])
        self.assertFalse(daily["2026-12-06"]["rain_observed"])


class TestScoringAndBaselines(unittest.TestCase):
    def test_perfect_vs_noisy_score(self) -> None:
        gt = {
            "pack_date": "2026-12-05",
            "l1_station": {
                "ZBAA": {"2026-12-06": {"tmax_c": 1.0, "tmin_c": -4.0, "precip_mm": 2.0, "max_wind_kt": 10.0}}
            },
            "l2_events": {
                "ZBAA": {"2026-12-06": {"snow": True, "heavy_rain": False, "cold_snap": False}}
            },
            "l3_gradients": {
                "ZBAA-ZSPD": {"2026-12-06": {"delta_tmax_c": -11.0}}
            },
        }
        perfect = {
            "model": "oracle",
            "category": "llm_agent",
            "pack_date": "2026-12-05",
            "l1_station": {
                "ZBAA": {"2026-12-06": {"tmax_c": 1.0, "tmin_c": -4.0, "precip_mm": 2.0, "max_wind_kt": 10.0}}
            },
            "l2_events": {
                "ZBAA": {"2026-12-06": {"snow_prob": 1.0, "heavy_rain_prob": 0.0, "cold_snap_prob": 0.0}}
            },
            "l3_gradients": {
                "ZBAA-ZSPD": {"2026-12-06": {"delta_tmax_c": -11.0}}
            },
        }
        sc = score_submission(perfect, gt)
        self.assertEqual(sc["composite_score"], 1.0)
        self.assertEqual(sc["completeness"], 1.0)
        self.assertEqual(sc["l2"]["brier_overall"], 0.0)

    def test_deterministic_baselines(self) -> None:
        pack = {
            "pack_date": "2026-12-05",
            "target_dates": ["2026-12-06"],
            "l3_gradient_pairs": [{"pair": "ZBAA-ZSPD", "station_a": "ZBAA", "station_b": "ZSPD"}],
            "stations": {
                "ZBAA": {
                    "meta": {"icao": "ZBAA"},
                    "track_a_observations": {
                        "metar_daily_past72h": {"2026-12-05": {"tmax_c": 3.0, "tmin_c": -3.0, "max_wind_kt": 8.0, "snow_observed": False}},
                        "open_meteo_past_daily": {"2026-12-05": {"tmax_c": 3.0, "tmin_c": -3.0, "precip_mm": 0.0, "max_wind_kt": 8.0}},
                    },
                    "track_b_nwp_forecasts": {
                        "ecmwf_ifs025": {"2026-12-06": {"tmax_c": 1.0, "tmin_c": -4.0, "precip_mm": 1.5, "snowfall_cm": 1.2, "max_wind_kt": 10.0}},
                        "gfs_seamless": {"2026-12-06": {"tmax_c": 2.0, "tmin_c": -3.5, "precip_mm": 1.0, "snowfall_cm": 0.8, "max_wind_kt": 9.0}},
                        "icon_seamless": {"2026-12-06": {"tmax_c": 0.5, "tmin_c": -4.5, "precip_mm": 2.0, "snowfall_cm": 1.5, "max_wind_kt": 11.0}},
                    },
                },
                "ZSPD": {
                    "meta": {"icao": "ZSPD"},
                    "track_a_observations": {
                        "metar_daily_past72h": {"2026-12-05": {"tmax_c": 14.0, "tmin_c": 7.0, "max_wind_kt": 12.0, "snow_observed": False}},
                        "open_meteo_past_daily": {"2026-12-05": {"tmax_c": 14.0, "tmin_c": 7.0, "precip_mm": 0.0, "max_wind_kt": 12.0}},
                    },
                    "track_b_nwp_forecasts": {
                        "ecmwf_ifs025": {"2026-12-06": {"tmax_c": 13.0, "tmin_c": 6.0, "precip_mm": 0.0, "snowfall_cm": 0.0, "max_wind_kt": 10.0}},
                        "gfs_seamless": {"2026-12-06": {"tmax_c": 12.5, "tmin_c": 6.5, "precip_mm": 0.0, "snowfall_cm": 0.0, "max_wind_kt": 11.0}},
                        "icon_seamless": {"2026-12-06": {"tmax_c": 13.5, "tmin_c": 5.5, "precip_mm": 0.0, "snowfall_cm": 0.0, "max_wind_kt": 9.0}},
                    },
                },
            },
        }
        baselines = build_deterministic_baselines(pack)
        names = [b["model"] for b in baselines]
        self.assertEqual(names, ["persistence", "ecmwf_ifs025", "gfs_seamless", "icon_seamless", "ensemble_mean"])
        ens = next(b for b in baselines if b["model"] == "ensemble_mean")
        self.assertAlmostEqual(ens["l1_station"]["ZBAA"]["2026-12-06"]["tmax_c"], 1.17, places=2)


if __name__ == "__main__":
    unittest.main()
