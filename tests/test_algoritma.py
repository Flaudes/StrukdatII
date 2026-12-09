import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from algoritma import (
    Graph,
    bangun_route_tree,
    bfs_graph,
    bfs_tree,
    cetak_tree_ascii,
    dfs_graph,
    dfs_tree,
    dijkstra,
    dijkstra_dengan_jejak,
    render_graph_svg,
    render_tree_svg,
    rute_greedy,
    rute_sesuai_urutan,
)


def _buat_graph_uji() -> Graph:
    g = Graph()
    nodes = [
        ("A", "Titik A", -7.280, 112.790),
        ("B", "Titik B", -7.275, 112.780),
        ("C", "Titik C", -7.265, 112.752),
        ("D", "Titik D", -7.289, 112.675),
    ]
    for nid, nama, lat, lon in nodes:
        g.tambah_simpul(nid, nama, lat, lon)

    # Set bobot eksplisit tanpa jaringan untuk unit test deterministik
    g._tambah_sisi_dari_data("A", "B", 1.8, [[-7.280, 112.790], [-7.275, 112.780]])
    g._tambah_sisi_dari_data("B", "C", 3.4, [[-7.275, 112.780], [-7.265, 112.752]])
    g._tambah_sisi_dari_data("C", "D", 9.2, [[-7.265, 112.752], [-7.289, 112.675]])
    g._tambah_sisi_dari_data("A", "D", 14.0, [[-7.280, 112.790], [-7.289, 112.675]])
    return g


def test_dijkstra_shortest_and_same_node():
    g = _buat_graph_uji()
    dist, jalur, coords = dijkstra(g, "A", "D")
    assert dist == 14.0
    assert jalur == ["A", "D"]
    assert len(coords) == 2

    # Edge case start == goal tidak boleh menghasilkan koordinat kosong
    dist0, jalur0, coords0, jejak0 = dijkstra_dengan_jejak(g, "A", "A")
    assert dist0 == 0.0
    assert jalur0 == ["A"]
    assert len(coords0) == 1
    assert len(jejak0) == 1


def test_sesuai_urutan_vs_greedy_zigzag():
    g = _buat_graph_uji()
    # User memasukkan urutan zig-zag: D (jauh) -> B (dekat) -> C (tengah)
    seq = rute_sesuai_urutan(g, "A", ["D", "B", "C"])
    greedy = rute_greedy(g, "A", ["D", "B", "C"])

    assert seq["urutan_ids"] == ["A", "D", "B", "C"]
    assert greedy["urutan_ids"] == ["A", "B", "C", "D"]
    assert greedy["total_jarak_km"] < seq["total_jarak_km"]
    assert len(greedy["log_keputusan"]) == 3


def test_deduplikasi_dan_filter_start():
    g = _buat_graph_uji()
    seq = rute_sesuai_urutan(g, "A", ["A", "B", "B", "C"])
    greedy = rute_greedy(g, "A", ["A", "B", "B", "C"])
    assert seq["urutan_ids"] == ["A", "B", "C"]
    assert greedy["urutan_ids"] == ["A", "B", "C"]


def test_tree_bfs_dfs_dan_svg():
    g = _buat_graph_uji()
    greedy = rute_greedy(g, "A", ["D", "B", "C"])
    tree = bangun_route_tree(greedy)

    ascii_out = cetak_tree_ascii(tree)
    assert "START: Titik A" in ascii_out
    assert len(bfs_tree(tree)) >= 4
    assert len(dfs_tree(tree)) >= 4

    bfs_res = bfs_graph(g, "A")
    dfs_res = dfs_graph(g, "A")
    assert set(bfs_res["visited_ids"]) == {"A", "B", "C", "D"}
    assert len(dfs_res) == 4

    svg_g = render_graph_svg(g, [r["jalur_simpul_ids"] for r in greedy["ruas"]], "A", {"B": 1, "C": 2, "D": 3})
    svg_t = render_tree_svg(tree)
    assert "<svg" in svg_g and "</svg>" in svg_g
    assert "<svg" in svg_t and "</svg>" in svg_t


if __name__ == "__main__":
    test_dijkstra_shortest_and_same_node()
    test_sesuai_urutan_vs_greedy_zigzag()
    test_deduplikasi_dan_filter_start()
    test_tree_bfs_dfs_dan_svg()
    print("All algorithm unit tests passed!")
