import copy
from concurrent.futures import ThreadPoolExecutor
from algoritma.utils import ambil_rute_jalan_osm, haversine_km


class Graph:
    """
    Merepresentasikan peta sebagai Weighted Graph G = (V, E):
    - V (Vertices): Titik lokasi (Titik Awal, Titik Tujuan, dan Titik Persimpangan).
    - E (Edges)   : Ruas jalan penghubung dengan bobot jarak jalan nyata (km).
    """

    def __init__(self):
        self.nodes: dict[str, dict] = {}
        # Adjacency list: {node_id: [(tetangga_id, jarak_km, list_koordinat_jalan), ...]}
        self.adj: dict[str, list[tuple[str, float, list[list[float]]]]] = {}

    def tambah_simpul(
        self, node_id: str, nama: str, lat: float, lon: float, is_landmark: bool = True
    ):
        self.nodes[node_id] = {
            "id": node_id,
            "nama": nama,
            "lat": lat,
            "lon": lon,
            "is_landmark": is_landmark,
        }
        if node_id not in self.adj:
            self.adj[node_id] = []

    def _tambah_sisi_dari_data(
        self, u: str, v: str, jarak_km: float, coords: list[list[float]], dua_arah: bool = True
    ):
        self.adj[u].append((v, jarak_km, coords))
        if dua_arah:
            self.adj[v].append((u, jarak_km, list(reversed(coords))))

    def tambah_sisi(self, u: str, v: str, dua_arah: bool = True):
        c1 = (self.nodes[u]["lat"], self.nodes[u]["lon"])
        c2 = (self.nodes[v]["lat"], self.nodes[v]["lon"])
        jarak_km, coords = ambil_rute_jalan_osm(c1, c2)
        self._tambah_sisi_dari_data(u, v, jarak_km, coords, dua_arah=dua_arah)

    def tambah_banyak_sisi(self, daftar_sisi: list[tuple[str, str]], dua_arah: bool = True):
        """Menambahkan banyak ruas jalan secara paralel agar inisialisasi Graph cepat."""

        def _fetch(pair: tuple[str, str]):
            u, v = pair
            c1 = (self.nodes[u]["lat"], self.nodes[u]["lon"])
            c2 = (self.nodes[v]["lat"], self.nodes[v]["lon"])
            jarak_km, coords = ambil_rute_jalan_osm(c1, c2)
            return u, v, jarak_km, coords

        with ThreadPoolExecutor(max_workers=6) as executor:
            for u, v, jarak_km, coords in executor.map(_fetch, daftar_sisi):
                self._tambah_sisi_dari_data(u, v, jarak_km, coords, dua_arah=dua_arah)

    def cari_simpul_terdekat(
        self, lat: float, lon: float, maks_jarak_km: float = 0.45
    ) -> str | None:
        """Mengembalikan node_id terdekat jika berada dalam radius maks_jarak_km."""
        terbaik_id = None
        jarak_min = maks_jarak_km
        for nid, node in self.nodes.items():
            d = haversine_km(lat, lon, node["lat"], node["lon"])
            if d <= jarak_min:
                jarak_min = d
                terbaik_id = nid
        return terbaik_id

    def hubungkan_titik_kustom(
        self, custom_id: str, nama: str, lat: float, lon: float, k_terdekat: int = 2
    ):
        """Menambahkan titik hasil klik peta ke Graph dan menyambungkannya ke k simpul terdekat."""
        simpul_lama = list(self.nodes.keys())
        self.tambah_simpul(custom_id, nama, lat, lon, is_landmark=True)

        daftar_jarak = []
        for nid in simpul_lama:
            n = self.nodes[nid]
            d = haversine_km(lat, lon, n["lat"], n["lon"])
            daftar_jarak.append((d, nid))

        daftar_jarak.sort(key=lambda x: x[0])
        sisi_baru = [(custom_id, nid_terdekat) for _, nid_terdekat in daftar_jarak[:k_terdekat]]
        self.tambah_banyak_sisi(sisi_baru, dua_arah=True)

    def daftar_sisi_unik(self) -> list[tuple[str, str, float, list[list[float]]]]:
        """Mengembalikan daftar sisi unik untuk graph tak berarah."""
        sisi = []
        seen = set()
        for u, daftar_tetangga in self.adj.items():
            for v, bobot, coords in daftar_tetangga:
                pasangan = tuple(sorted((u, v)))
                if pasangan not in seen:
                    seen.add(pasangan)
                    sisi.append((u, v, bobot, coords))
        return sisi

    def jumlah_simpul(self) -> int:
        return len(self.nodes)

    def jumlah_sisi(self) -> int:
        return sum(len(tetangga) for tetangga in self.adj.values()) // 2

    def kloning(self) -> "Graph":
        return copy.deepcopy(self)
