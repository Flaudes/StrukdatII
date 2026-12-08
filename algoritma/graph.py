import copy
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

    def tambah_sisi(self, u: str, v: str, dua_arah: bool = True):
        c1 = (self.nodes[u]["lat"], self.nodes[u]["lon"])
        c2 = (self.nodes[v]["lat"], self.nodes[v]["lon"])
        jarak_km, coords = ambil_rute_jalan_osm(c1, c2)

        self.adj[u].append((v, jarak_km, coords))
        if dua_arah:
            self.adj[v].append((u, jarak_km, list(reversed(coords))))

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
        for _, nid_terdekat in daftar_jarak[:k_terdekat]:
            self.tambah_sisi(custom_id, nid_terdekat, dua_arah=True)

    def jumlah_simpul(self) -> int:
        return len(self.nodes)

    def jumlah_sisi(self) -> int:
        return sum(len(tetangga) for tetangga in self.adj.values()) // 2

    def kloning(self) -> "Graph":
        return copy.deepcopy(self)