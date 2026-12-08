import heapq
from algoritma.graph import Graph


def dijkstra(
    graph: Graph, start_id: str, goal_id: str
) -> tuple[float, list[str], list[list[float]]]:
    """
    Mencari jalur terpendek berdasarkan bobot jarak jalan (km) dari start_id ke goal_id
    menggunakan Min-Heap Priority Queue (heapq).
    """
    jarak = {nid: float("inf") for nid in graph.nodes}
    sebelumnya = {nid: None for nid in graph.nodes}
    edge_coords_map = {}

    jarak[start_id] = 0.0
    pq = [(0.0, start_id)]  # (akumulasi_jarak, node_id)

    while pq:
        curr_dist, curr_node = heapq.heappop(pq)

        if curr_node == goal_id:
            break
        if curr_dist > jarak[curr_node]:
            continue

        for tetangga, bobot, coords in graph.adj.get(curr_node, []):
            jarak_baru = curr_dist + bobot
            if jarak_baru < jarak[tetangga]:
                jarak[tetangga] = jarak_baru
                sebelumnya[tetangga] = curr_node
                edge_coords_map[(curr_node, tetangga)] = coords
                heapq.heappush(pq, (jarak_baru, tetangga))

    # Rekonstruksi jalur simpul dari goal_id mundur ke start_id
    jalur = []
    curr = goal_id
    while curr is not None:
        jalur.append(curr)
        curr = sebelumnya[curr]
    jalur.reverse()

    if not jalur or jalur[0] != start_id:
        return float("inf"), [], []

    # Gabungkan koordinat jalan raya untuk setiap segmen pada jalur terpendek
    gabungan_coords = []
    for i in range(len(jalur) - 1):
        segmen = edge_coords_map.get((jalur[i], jalur[i + 1]), [])
        if gabungan_coords and segmen:
            gabungan_coords.extend(segmen[1:])
        else:
            gabungan_coords.extend(segmen)

    return round(jarak[goal_id], 3), jalur, gabungan_coords