from collections import deque
from algoritma.graph import Graph
from algoritma.tree import RouteTreeNode


def bfs_graph(graph: Graph, start_id: str) -> dict:
    """
    Penelusuran Graph secara melebar (level-by-level) menggunakan Queue (FIFO).
    Digunakan untuk memverifikasi keterjangkauan (reachability) semua titik tujuan
    dari titik awal serta menghitung jumlah hop minimum.
    """
    visited = {start_id}
    queue = deque([start_id])
    urutan_kunjungan = []
    jarak_hop = {start_id: 0}

    while queue:
        curr = queue.popleft()
        urutan_kunjungan.append(graph.nodes[curr]["nama"])

        for tetangga, _, _ in graph.adj.get(curr, []):
            if tetangga not in visited:
                visited.add(tetangga)
                jarak_hop[tetangga] = jarak_hop[curr] + 1
                queue.append(tetangga)

    return {
        "visited_ids": visited,
        "urutan": urutan_kunjungan,
        "jarak_hop": jarak_hop,
    }


def bfs_tree(root: RouteTreeNode) -> list[str]:
    """BFS (Level-Order Traversal) pada Route Tree menggunakan Queue (FIFO)."""
    hasil = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        hasil.append(node.label)
        for child in node.children:
            queue.append(child)
    return hasil