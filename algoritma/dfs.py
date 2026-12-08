from algoritma.graph import Graph
from algoritma.tree import RouteTreeNode


def dfs_graph(graph: Graph, start_id: str) -> list[str]:
    """
    Penelusuran Graph secara mendalam (cabang demi cabang) menggunakan Rekursi / Stack (LIFO).
    """
    visited = set()
    urutan_kunjungan = []

    def _dfs_rekursif(node_id: str):
        visited.add(node_id)
        urutan_kunjungan.append(graph.nodes[node_id]["nama"])
        for tetangga, _, _ in graph.adj.get(node_id, []):
            if tetangga not in visited:
                _dfs_rekursif(tetangga)

    _dfs_rekursif(start_id)
    return urutan_kunjungan


def dfs_tree(root: RouteTreeNode) -> list[str]:
    """DFS (Pre-Order Traversal) pada Route Tree menggunakan Rekursi."""
    hasil = []

    def _preorder(node: RouteTreeNode):
        hasil.append(node.label)
        for child in node.children:
            _preorder(child)

    _preorder(root)
    return hasil