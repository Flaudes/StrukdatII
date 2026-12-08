import math
import requests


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
    Jika offline/timeout, otomatis memakai estimasi Haversine agar aplikasi tetap berjalan.
    """
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson"
    )
    try:
        resp = requests.get(url, timeout=4)
        data = resp.json()
        if data.get("code") == "Ok" and data.get("routes"):
            rute = data["routes"][0]
            jarak_km = round(rute["distance"] / 1000.0, 3)
            # GeoJSON memakai format [lon, lat], dibalik ke [lat, lon] untuk Folium
            coords = [[c[1], c[0]] for c in rute["geometry"]["coordinates"]]
            return jarak_km, coords
    except Exception:
        pass

    jarak_fallback = round(haversine_km(lat1, lon1, lat2, lon2) * 1.25, 3)
    return jarak_fallback, [[lat1, lon1], [lat2, lon2]]