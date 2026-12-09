import heapq
from algoritma.graph import Graph


def dijkstra_dengan_jejak(
    graph: Graph, start_id: str, goal_id: str
) -> tuple[float, list[str], list[list[float]], list[dict]]:
    """
    Mencari jalur terpendek berdasarkan bobot jarak jalan (km) dari start_id ke goal_id
    menggunakan Min-Heap Priority Queue (heapq), sekaligus merekam jejak setiap langkah
    ekspansi dan relaksasi sisi untuk keperluan pembelajaran (Inspector Dijkstra).
    """
    if start_id == goal_id:
        node = graph.nodes[start_id]
        return 0.0, [start_id], [[node["lat"], node["lon"]]], [
            {
                "langkah": 1,
                "simpul": node["nama"],
                "jarak_km": 0.0,
                "aksi": "Titik awal sama dengan titik tujuan (jarak 0 km).",
            }
        ]

    jarak = {nid: float("inf") for nid in graph.nodes}
    sebelumnya = {nid: None for nid in graph.nodes}
    edge_coords_map = {}

    jarak[start_id] = 0.0
    pq = [(0.0, start_id)]  # (akumulasi_jarak, node_id)
    jejak = []
    langkah = 1

    while pq:
        curr_dist, curr_node = heapq.heappop(pq)

        if curr_dist > jarak[curr_node]:
            continue

        relaksasi_list = []
        if curr_node == goal_id:
            jejak.append(
                {
                    "langkah": langkah,
                    "simpul": graph.nodes[curr_node]["nama"],
                    "jarak_km": round(curr_dist, 3),
                    "aksi": f"Goal [{graph.nodes[goal_id]['nama']}] tercapai! Pencarian dihentikan.",
                }
            )
            break

        for tetangga, bobot, coords in graph.adj.get(curr_node, []):
            jarak_baru = round(curr_dist + bobot, 3)
            if jarak_baru < jarak[tetangga]:
                jarak[tetangga] = jarak_baru
                sebelumnya[tetangga] = curr_node
                edge_coords_map[(curr_node, tetangga)] = coords
                heapq.heappush(pq, (jarak_baru, tetangga))
                relaksasi_list.append(
                    f"{graph.nodes[tetangga]['nama']} ({jarak_baru} km)"
                )

        aksi_txt = (
            "Relaksasi -> " + ", ".join(relaksasi_list)
            if relaksasi_list
            else "Tidak ada jarak tetangga yang membaik"
        )
        jejak.append(
            {
                "langkah": langkah,
                "simpul": graph.nodes[curr_node]["nama"],
                "jarak_km": round(curr_dist, 3),
                "aksi": aksi_txt,
            }
        )
        langkah += 1

    # Rekonstruksi jalur simpul dari goal_id mundur ke start_id
    jalur = []
    curr = goal_id
    while curr is not None:
        jalur.append(curr)
        curr = sebelumnya[curr]
    jalur.reverse()

    if not jalur or jalur[0] != start_id:
        return float("inf"), [], [], jejak

    # Gabungkan koordinat jalan raya untuk setiap segmen pada jalur terpendek
    gabungan_coords = []
    for i in range(len(jalur) - 1):
        segmen = edge_coords_map.get((jalur[i], jalur[i + 1]), [])
        if gabungan_coords and segmen:
            gabungan_coords.extend(segmen[1:])
        else:
            gabungan_coords.extend(segmen)

    return round(jarak[goal_id], 3), jalur, gabungan_coords, jejak


def dijkstra(
    graph: Graph, start_id: str, goal_id: str
) -> tuple[float, list[str], list[list[float]]]:
    """
    Mencari jalur terpendek berdasarkan bobot jarak jalan (km) dari start_id ke goal_id
    menggunakan Min-Heap Priority Queue (heapq).
    """
    jarak_km, jalur, coords, _ = dijkstra_dengan_jejak(graph, start_id, goal_id)
    return jarak_km, jalur, coords
