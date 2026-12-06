"""Curated global & China meteorological station registry (ICAO/WMO).

Covers 10 core Chinese cities + 30 global stations spanning coastal, inland,
highland, high-latitude, monsoon, arid, and tropical climate regimes.
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Station:
    icao: str
    name: str
    country: str
    region: str          # "china" | "east_asia" | "north_america" | "europe" | "other_global"
    climate_zone: str    # "continental" | "coastal" | "highland" | "high_latitude" | "tropical" | "arid"
    lat: float
    lon: float
    elevation_m: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


STATIONS: tuple[Station, ...] = (
    # --- China Core (10 stations) ---
    Station("ZBAA", "Beijing Capital", "CN", "china", "continental", 40.0799, 116.6031, 35),
    Station("ZSPD", "Shanghai Pudong", "CN", "china", "coastal", 31.1443, 121.8083, 4),
    Station("ZGGG", "Guangzhou Baiyun", "CN", "china", "tropical", 23.3924, 113.2988, 15),
    Station("ZGSZ", "Shenzhen Bao'an", "CN", "china", "coastal", 22.6393, 113.8107, 4),
    Station("ZUUU", "Chengdu Shuangliu", "CN", "china", "continental", 30.5785, 103.9471, 495),
    Station("ZHHH", "Wuhan Tianhe", "CN", "china", "continental", 30.7838, 114.2081, 35),
    Station("ZYHB", "Harbin Taiping", "CN", "china", "high_latitude", 45.6234, 126.2503, 139),
    Station("ZWWW", "Urumqi Diwopu", "CN", "china", "arid", 43.9071, 87.4742, 648),
    Station("ZPPP", "Kunming Changshui", "CN", "china", "highland", 25.1019, 102.9292, 2103),
    Station("ZULS", "Lhasa Gonggar", "CN", "china", "highland", 29.2978, 90.9119, 3570),
    # --- East & Southeast Asia (6 stations) ---
    Station("RJTT", "Tokyo Haneda", "JP", "east_asia", "coastal", 35.5494, 139.7798, 6),
    Station("RJCC", "Sapporo New Chitose", "JP", "east_asia", "high_latitude", 42.7752, 141.6923, 25),
    Station("RKSI", "Seoul Incheon", "KR", "east_asia", "coastal", 37.4602, 126.4407, 7),
    Station("VHHH", "Hong Kong Intl", "HK", "east_asia", "coastal", 22.3080, 113.9185, 9),
    Station("RCTP", "Taipei Taoyuan", "TW", "east_asia", "coastal", 25.0797, 121.2342, 33),
    Station("WSSS", "Singapore Changi", "SG", "east_asia", "tropical", 1.3644, 103.9915, 7),
    # --- North America (7 stations) ---
    Station("KJFK", "New York JFK", "US", "north_america", "coastal", 40.6413, -73.7781, 4),
    Station("KORD", "Chicago O'Hare", "US", "north_america", "continental", 41.9742, -87.9073, 204),
    Station("KDEN", "Denver Intl", "US", "north_america", "highland", 39.8561, -104.6737, 1656),
    Station("KLAX", "Los Angeles Intl", "US", "north_america", "coastal", 33.9416, -118.4085, 38),
    Station("KMIA", "Miami Intl", "US", "north_america", "tropical", 25.7959, -80.2870, 3),
    Station("PAFA", "Fairbanks Intl", "US", "north_america", "high_latitude", 64.8151, -147.8563, 134),
    Station("CYYZ", "Toronto Pearson", "CA", "north_america", "continental", 43.6777, -79.6248, 173),
    # --- Europe (8 stations) ---
    Station("EGLL", "London Heathrow", "GB", "europe", "coastal", 51.4700, -0.4543, 25),
    Station("LFPG", "Paris Charles de Gaulle", "FR", "europe", "continental", 49.0097, 2.5479, 119),
    Station("EDDF", "Frankfurt Main", "DE", "europe", "continental", 50.0379, 8.5622, 111),
    Station("LEMD", "Madrid Barajas", "ES", "europe", "arid", 40.4983, -3.5676, 610),
    Station("LIRF", "Rome Fiumicino", "IT", "europe", "coastal", 41.8003, 12.2389, 5),
    Station("ENGM", "Oslo Gardermoen", "NO", "europe", "high_latitude", 60.1976, 11.1004, 208),
    Station("EFHK", "Helsinki Vantaa", "FI", "europe", "high_latitude", 60.3172, 24.9633, 55),
    Station("BIKF", "Reykjavik Keflavik", "IS", "europe", "high_latitude", 63.9850, -22.6056, 52),
    # --- Global South / Other (9 stations) ---
    Station("UUEE", "Moscow Sheremetyevo", "RU", "other_global", "high_latitude", 55.9726, 37.4146, 192),
    Station("VIDP", "New Delhi Indira Gandhi", "IN", "other_global", "continental", 28.5562, 77.1000, 237),
    Station("OMDB", "Dubai Intl", "AE", "other_global", "arid", 25.2532, 55.3657, 19),
    Station("HECA", "Cairo Intl", "EG", "other_global", "arid", 30.1219, 31.4056, 116),
    Station("FAOR", "Johannesburg OR Tambo", "ZA", "other_global", "highland", -26.1367, 28.2411, 1694),
    Station("YSSY", "Sydney Kingsford Smith", "AU", "other_global", "coastal", -33.9399, 151.1753, 6),
    Station("NZAA", "Auckland Intl", "NZ", "other_global", "coastal", -37.0082, 174.7850, 7),
    Station("SBGR", "Sao Paulo Guarulhos", "BR", "other_global", "tropical", -23.4356, -46.4731, 750),
    Station("MMMX", "Mexico City Intl", "MX", "other_global", "highland", 19.4361, -99.0719, 2230),
)

STATION_BY_ICAO: dict[str, Station] = {s.icao: s for s in STATIONS}

# Canonical regional gradient pairs (L3 tasks)
GRADIENT_PAIRS: tuple[tuple[str, str, str], ...] = (
    ("ZBAA", "ZSPD", "Beijing-Shanghai N-S thermal gradient"),
    ("ZYHB", "ZGGG", "Harbin-Guangzhou continental-tropical gradient"),
    ("ZBAA", "ZULS", "Beijing-Lhasa lowland-plateau gradient"),
    ("KJFK", "KMIA", "US East Coast N-S gradient"),
    ("PAFA", "KLAX", "Alaska-California Pacific gradient"),
    ("ENGM", "LEMD", "Nordic-Iberian European gradient"),
    ("RJCC", "RJTT", "Hokkaido-Tokyo winter front gradient"),
    ("UUEE", "OMDB", "Eurasian high-lat to desert gradient"),
)


def sample_stations_for_date(
    date_str: str,
    n_china: int = 4,
    n_global: int = 8,
    always_include: tuple[str, ...] = ("ZBAA",),
) -> list[Station]:
    """Deterministically stratify stations for a given YYYY-MM-DD date.

    Uses a SHA-256 seed derived from `date_str` so daily packs are reproducible
    yet unpredictable ahead of time, spanning China + diverse global climate zones.
    """
    seed = int(hashlib.sha256(f"nwb:{date_str}".encode("utf-8")).hexdigest()[:16], 16)
    rng = random.Random(seed)

    selected: list[Station] = []
    seen: set[str] = set()

    for icao in always_include:
        if icao in STATION_BY_ICAO and icao not in seen:
            selected.append(STATION_BY_ICAO[icao])
            seen.add(icao)

    china_pool = [s for s in STATIONS if s.region == "china" and s.icao not in seen]
    rng.shuffle(china_pool)
    need_china = max(0, n_china - sum(1 for s in selected if s.region == "china"))
    for s in china_pool[:need_china]:
        selected.append(s)
        seen.add(s.icao)

    # Stratify global picks across climate zones first
    global_pool = [s for s in STATIONS if s.region != "china" and s.icao not in seen]
    zones = sorted({s.climate_zone for s in global_pool})
    rng.shuffle(zones)
    picked_global: list[Station] = []
    for z in zones:
        if len(picked_global) >= n_global:
            break
        candidates = [s for s in global_pool if s.climate_zone == z and s.icao not in seen]
        if candidates:
            choice = rng.choice(candidates)
            picked_global.append(choice)
            seen.add(choice.icao)

    remaining_global = [s for s in global_pool if s.icao not in seen]
    rng.shuffle(remaining_global)
    for s in remaining_global:
        if len(picked_global) >= n_global:
            break
        picked_global.append(s)
        seen.add(s.icao)

    selected.extend(picked_global)
    return selected
