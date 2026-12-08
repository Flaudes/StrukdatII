from algoritma.dijkstra import dijkstra
from algoritma.graph import Graph


def rute_sesuai_urutan(graph: Graph, start_id: str, tujuan_ids: list[str]) -> dict:
    """
    Mode 1 — Sesuai Urutan (Sequential Routing):
    Mengunjungi seluruh titik tujuan persis sesuai urutan yang dimasukkan pengguna.
    Jarak tiap ruas dihitung menggunakan Dijkstra.
    """
    curr_id = start_id
    daftar_ruas = []
    total_jarak = 0.0
    urutan_kunjungan = [graph.nodes[start_id]["nama"]]

    for tid in tujuan_ids:
        jarak_km, jalur_ids, coords = dijkstra(graph, curr_id, tid)
        total_jarak = round(total_jarak + jarak_km, 3)

        daftar_ruas.append({
            "dari_id": curr_id,
            "ke_id": tid,
            "dari_nama": graph.nodes[curr_id]["nama"],
            "ke_nama": graph.nodes[tid]["nama"],
            "jarak_km": jarak_km,
            "jalur_simpul": [graph.nodes[nid]["nama"] for nid in jalur_ids],
            "koordinat": coords,
        })
        urutan_kunjungan.append(graph.nodes[tid]["nama"])
        curr_id = tid

    return {
        "mode": "Sesuai Urutan",
        "urutan_kunjungan": urutan_kunjungan,
        "ruas": daftar_ruas,
        "total_jarak_km": total_jarak,
    }


def rute_greedy(graph: Graph, start_id: str, tujuan_ids: list[str]) -> dict:
    """
    Mode 2 — Otomatis (Greedy Algorithm - Nearest Neighbor):
    Urutan pengguna diabaikan. Dari posisi saat ini, selalu memilih titik tujuan
    yang belum dikunjungi dengan jarak Dijkstra paling dekat (locally optimal choice).
    """
    curr_id = start_id
    belum_dikunjungi = list(dict.fromkeys(tujuan_ids))
    daftar_ruas = []
    total_jarak = 0.0
    urutan_kunjungan = [graph.nodes[start_id]["nama"]]
    log_keputusan = []

    iterasi = 1
    while belum_dikunjungi:
        kandidat_terdekat = None
        jarak_terpendek = float("inf")
        jalur_terbaik = []
        coords_terbaik = []
        catatan_kandidat = []

        # Evaluasi jarak Dijkstra dari posisi saat ini ke semua tujuan yang tersisa
        for kandidat_id in belum_dikunjungi:
            jarak_km, jalur_ids, coords = dijkstra(graph, curr_id, kandidat_id)
            catatan_kandidat.append(f"{graph.nodes[kandidat_id]['nama']} ({jarak_km} km)")
            if jarak_km < jarak_terpendek:
                jarak_terpendek = jarak_km
                kandidat_terdekat = kandidat_id
                jalur_terbaik = jalur_ids
                coords_terbaik = coords

        log_keputusan.append(
            f"Iterasi {iterasi} dari [{graph.nodes[curr_id]['nama']}]: "
            f"Kandidat = {', '.join(catatan_kandidat)} -> PILIH TERDEKAT: "
            f"[{graph.nodes[kandidat_terdekat]['nama']}] ({jarak_terpendek} km)"
        )

        total_jarak = round(total_jarak + jarak_terpendek, 3)
        daftar_ruas.append({
            "dari_id": curr_id,
            "ke_id": kandidat_terdekat,
            "dari_nama": graph.nodes[curr_id]["nama"],
            "ke_nama": graph.nodes[kandidat_terdekat]["nama"],
            "jarak_km": jarak_terpendek,
            "jalur_simpul": [graph.nodes[nid]["nama"] for nid in jalur_terbaik],
            "koordinat": coords_terbaik,
        })

        urutan_kunjungan.append(graph.nodes[kandidat_terdekat]["nama"])
        belum_dikunjungi.remove(kandidat_terdekat)
        curr_id = kandidat_terdekat
        iterasi += 1

    return {
        "mode": "Otomatis (Greedy Algorithm)",
        "urutan_kunjungan": urutan_kunjungan,
        "ruas": daftar_ruas,
        "total_jarak_km": total_jarak,
        "log_keputusan": log_keputusan,
    }