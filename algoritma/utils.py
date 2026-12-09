import json
import math
import threading
from pathlib import Path

import requests

_CACHE_LOCK = threading.Lock()
_MEMORY_CACHE: dict[str, tuple[float, list[list[float]]]] = {}
_CACHE_FILE = Path(__file__).resolve().parent.parent / "data" / "osrm_cache.json"


def _load_disk_cache() -> None:
    """Memuat cache rute OSRM dari disk agar startup aplikasi instan dan tahan offline."""
    if not _CACHE_FILE.exists():
        return
    try:
        raw = json.loads(_CACHE_FILE.read_text(encoding="utf-8"))
        for key, val in raw.items():
            _MEMORY_CACHE[key] = (float(val["jarak_km"]), val["coords"])
    except Exception:
        pass


_load_disk_cache()


def _cache_key(coord1: tuple[float, float], coord2: tuple[float, float]) -> str:
    return f"{coord1[0]:.5f},{coord1[1]:.5f}->{coord2[0]:.5f},{coord2[1]:.5f}"


def simpan_disk_cache() -> None:
    """Menyimpan cache rute OSRM saat ini ke data/osrm_cache.json."""
    with _CACHE_LOCK:
        _CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            k: {"jarak_km": v[0], "coords": v[1]}
            for k, v in _MEMORY_CACHE.items()
        }
        _CACHE_FILE.write_text(json.dumps(payload), encoding="utf-8")


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Menghitung jarak garis lurus permukaan bumi (km) antara dua koordinat GPS."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return round(R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))), 3)


def ambil_rute_jalan_osm(
    coord1: tuple[float, float], coord2: tuple[float, float]
) -> tuple[float, list[list[float]]]:
    """
    Mengambil jarak jalan raya nyata (km) dan geometri belokan jalan dari OpenStreetMap (OSRM).
    Menggunakan cache lokal agar cepat; jika offline/timeout, otomatis memakai estimasi Haversine.
    """
    key = _cache_key(coord1, coord2)
    rev_key = _cache_key(coord2, coord1)

    with _CACHE_LOCK:
        if key in _MEMORY_CACHE:
            jarak_km, coords = _MEMORY_CACHE[key]
            return jarak_km, [list(pt) for pt in coords]
        if rev_key in _MEMORY_CACHE:
            jarak_km, coords = _MEMORY_CACHE[rev_key]
            return jarak_km, [list(pt) for pt in reversed(coords)]

    lat1, lon1 = coord1
    lat2, lon2 = coord2
    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson"
    )
    try:
        resp = requests.get(url, timeout=3)
        data = resp.json()
        if data.get("code") == "Ok" and data.get("routes"):
            rute = data["routes"][0]
            jarak_km = round(rute["distance"] / 1000.0, 3)
            # GeoJSON memakai format [lon, lat], dibalik ke [lat, lon] untuk Folium/PyDeck
            coords = [[c[1], c[0]] for c in rute["geometry"]["coordinates"]]
            with _CACHE_LOCK:
                _MEMORY_CACHE[key] = (jarak_km, coords)
            return jarak_km, [list(pt) for pt in coords]
    except Exception:
        pass

    jarak_fallback = round(haversine_km(lat1, lon1, lat2, lon2) * 1.25, 3)
    return jarak_fallback, [[lat1, lon1], [lat2, lon2]]
