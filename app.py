import folium
import streamlit as st
from streamlit_folium import st_folium

from algoritma import (
    Graph,
    bangun_route_tree,
    bfs_graph,
    bfs_tree,
    cetak_tree_ascii,
    dfs_graph,
    dfs_tree,
    rute_greedy,
    rute_sesuai_urutan,
)

st.set_page_config(
    page_title="GoRute Python — Navigasi Multi-Tujuan",
    page_icon="🗺️",
    layout="wide",
)


@st.cache_resource(show_spinner="Memuat jaringan jalan Surabaya dari OpenStreetMap...")
def inisialisasi_graph_surabaya() -> Graph:
    """Membangun Graph Jaringan Jalan Kota Surabaya (di-cache agar instan)."""
    g = Graph()

    lokasi = [
        ("ITS", "Kampus ITS Sukolilo", -7.2823, 112.7949, True),
        ("MERR_S", "Persimpangan MERR Semolowaru", -7.3025, 112.7808, False),
        ("GALAXY", "Galaxy Mall Surabaya", -7.2756, 112.7805, True),
        ("UNAIR_C", "Kampus C Unair Mulyorejo", -7.2683, 112.7845, True),
        ("KENJERAN", "Taman Hiburan Pantai Kenjeran", -7.2519, 112.7960, True),
        ("GUBENG", "Stasiun Surabaya Gubeng", -7.2654, 112.7520, True),
        ("TP", "Tunjungan Plaza", -7.2624, 112.7385, True),
        ("BALAI_KOTA", "Balai Kota Surabaya", -7.2592, 112.7470, True),
        ("PASAR_TURI", "Stasiun Pasar Turi", -7.2484, 112.7312, True),
        ("TUGU", "Tugu Pahlawan", -7.2458, 112.7378, True),
        ("WONOKROMO", "Stasiun & Terminal Wonokromo", -7.3015, 112.7382, True),
        ("KBS", "Kebun Binatang Surabaya (KBS)", -7.2959, 112.7366, True),
        ("ROYAL", "Royal Plaza Surabaya", -7.3089, 112.7347, True),
        ("CITO", "City of Tomorrow (CITO)", -7.3435, 112.7289, True),
        ("PAKUWON", "Pakuwon Mall Surabaya Barat", -7.2891, 112.6754, True),
        ("CIPUTRA", "Universitas Ciputra (UC)", -7.2856, 112.6315, True),
    ]

    for nid, nama, lat, lon, is_landmark in lokasi:
        g.tambah_simpul(nid, nama, lat, lon, is_landmark)

    ruas_jalan = [
        ("ITS", "GALAXY"),
        ("ITS", "MERR_S"),
        ("ITS", "UNAIR_C"),
        ("UNAIR_C", "GALAXY"),
        ("UNAIR_C", "KENJERAN"),
        ("GALAXY", "GUBENG"),
        ("MERR_S", "WONOKROMO"),
        ("GUBENG", "BALAI_KOTA"),
        ("GUBENG", "TP"),
        ("GUBENG", "KBS"),
        ("BALAI_KOTA", "TP"),
        ("BALAI_KOTA", "TUGU"),
        ("TP", "PASAR_TURI"),
        ("TP", "KBS"),
        ("TUGU", "PASAR_TURI"),
        ("KBS", "WONOKROMO"),
        ("WONOKROMO", "ROYAL"),
        ("ROYAL", "CITO"),
        ("TP", "PAKUWON"),
        ("WONOKROMO", "PAKUWON"),
        ("PAKUWON", "CIPUTRA"),
    ]

    for u, v in ruas_jalan:
        g.tambah_sisi(u, v, dua_arah=True)

    return g


BASE_GRAPH = inisialisasi_graph_surabaya()

# Inisialisasi Session State
if "titik_awal" not in st.session_state:
    st.session_state.titik_awal = None
if "daftar_tujuan" not in st.session_state:
    st.session_state.daftar_tujuan = []
if "last_click" not in st.session_state:
    st.session_state.last_click = None


def muat_contoh_surabaya():
    """Memuat skenario contoh zig-zag untuk membandingkan Sesuai Urutan vs Greedy."""
    st.session_state.titik_awal = {
        "node_id": "ITS",
        "nama": "Kampus ITS Sukolilo",
        "lat": -7.2823,
        "lon": 112.7949,
    }
    st.session_state.daftar_tujuan = [
        {"node_id": "PAKUWON", "nama": "Pakuwon Mall Surabaya Barat", "lat": -7.2891, "lon": 112.6754},
        {"node_id": "GALAXY", "nama": "Galaxy Mall Surabaya", "lat": -7.2756, "lon": 112.7805},
        {"node_id": "PASAR_TURI", "nama": "Stasiun Pasar Turi", "lat": -7.2484, "lon": 112.7312},
        {"node_id": "GUBENG", "nama": "Stasiun Surabaya Gubeng", "lat": -7.2654, "lon": 112.7520},
    ]


def reset_semua():
    st.session_state.titik_awal = None
    st.session_state.daftar_tujuan = []
    st.session_state.last_click = None


# ==============================================================================
# SIDEBAR: KONTROL INPUT TITIK & PILIHAN ALGORITMA
# ==============================================================================
with st.sidebar:
    st.title("🗺️ GoRute Python")
    st.caption("Navigasi Multi-Tujuan • Graph, Tree, BFS, DFS, Greedy & Dijkstra")

    col_demo, col_reset = st.columns(2)
    with col_demo:
        if st.button("🚀 Contoh Surabaya", use_container_width=True):
            muat_contoh_surabaya()
            st.rerun()
    with col_reset:
        if st.button("🗑️ Reset", use_container_width=True):
            reset_semua()
            st.rerun()

    st.divider()
    st.subheader("1. Input Lokasi")

    mode_klik = st.radio(
        "Saat klik langsung di peta:",
        ["Set Titik Awal", "Tambah Titik Tujuan"],
        horizontal=True,
    )

    # Pilihan dari Landmark Preset Surabaya
    landmark_dict = {
        f"{n['nama']} ({nid})": n
        for nid, n in BASE_GRAPH.nodes.items()
        if n["is_landmark"]
    }
    pilihan_preset = st.selectbox(
        "Atau pilih lokasi populer Surabaya:",
        ["-- Pilih Lokasi --"] + list(landmark_dict.keys()),
    )

    col_add1, col_add2 = st.columns(2)
    with col_add1:
        if st.button("Jadikan Titik Awal", use_container_width=True) and pilihan_preset != "-- Pilih Lokasi --":
            node = landmark_dict[pilihan_preset]
            st.session_state.titik_awal = {
                "node_id": node["id"],
                "nama": node["nama"],
                "lat": node["lat"],
                "lon": node["lon"],
            }
            st.rerun()
    with col_add2:
        if st.button("+ Tambah Tujuan", use_container_width=True) and pilihan_preset != "-- Pilih Lokasi --":
            node = landmark_dict[pilihan_preset]
            st.session_state.daftar_tujuan.append({
                "node_id": node["id"],
                "nama": node["nama"],
                "lat": node["lat"],
                "lon": node["lon"],
            })
            st.rerun()

    st.divider()
    st.subheader("2. Daftar Titik Perjalanan")

    if st.session_state.titik_awal:
        st.success(f"**START:** {st.session_state.titik_awal['nama']}")
    else:
        st.info("Klik peta atau pilih lokasi untuk menentukan **Titik Awal**.")

    if st.session_state.daftar_tujuan:
        for i, tujuan in enumerate(st.session_state.daftar_tujuan):
            c1, c2, c3, c4 = st.columns([6, 1.3, 1.3, 1.4])
            c1.markdown(f"**{i + 1}.** {tujuan['nama']}")
            if c2.button("↑", key=f"up_{i}") and i > 0:
                lst = st.session_state.daftar_tujuan
                lst[i], lst[i - 1] = lst[i - 1], lst[i]
                st.rerun()
            if c3.button("↓", key=f"dn_{i}") and i < len(st.session_state.daftar_tujuan) - 1:
                lst = st.session_state.daftar_tujuan
                lst[i], lst[i + 1] = lst[i + 1], lst[i]
                st.rerun()
            if c4.button("✕", key=f"del_{i}"):
                st.session_state.daftar_tujuan.pop(i)
                st.rerun()
    else:
        st.caption("Belum ada titik tujuan ditambahkan.")

    st.divider()
    st.subheader("3. Cara Menjalankan Rute")
    mode_rute = st.radio(
        "Pilih Mode Algoritma:",
        ["Otomatis (Greedy Algorithm)", "Sesuai Urutan"],
    )
    tampilkan_jaringan = st.checkbox("Tampilkan Jaringan Graph Jalan", value=True)


# ==============================================================================
# PROSES PERHITUNGAN GRAPH, DIJKSTRA, GREEDY, TREE, BFS & DFS
# ==============================================================================
hasil_seq = None
hasil_greedy = None
hasil_aktif = None
working_graph = None

if st.session_state.titik_awal and len(st.session_state.daftar_tujuan) >= 1:
    working_graph = BASE_GRAPH.kloning()

    awal = st.session_state.titik_awal
    if awal.get("node_id") in working_graph.nodes:
        start_id = awal["node_id"]
    else:
        start_id = "CUSTOM_START"
        working_graph.hubungkan_titik_kustom(start_id, awal["nama"], awal["lat"], awal["lon"])

    tujuan_ids = []
    for idx, t in enumerate(st.session_state.daftar_tujuan, start=1):
        if t.get("node_id") in working_graph.nodes:
            tujuan_ids.append(t["node_id"])
        else:
            cid = f"CUSTOM_DEST_{idx}"
            working_graph.hubungkan_titik_kustom(cid, t["nama"], t["lat"], t["lon"])
            tujuan_ids.append(cid)

    hasil_seq = rute_sesuai_urutan(working_graph, start_id, tujuan_ids)
    hasil_greedy = rute_greedy(working_graph, start_id, tujuan_ids)
    hasil_aktif = (
        hasil_greedy if mode_rute == "Otomatis (Greedy Algorithm)" else hasil_seq
    )


# ==============================================================================
# LAYOUT UTAMA: PETA INTERAKTIF (KIRI) & HASIL + INSPECTOR EAS (KANAN)
# ==============================================================================
col_peta, col_hasil = st.columns([1.45, 1.0], gap="large")

with col_peta:
    m = folium.Map(location=[-7.275, 112.745], zoom_start=12, tiles="OpenStreetMap")

    # 1. Gambar Jaringan Graph Dasar (Vertices & Edges)
    if tampilkan_jaringan:
        graf_tampil = working_graph if working_graph else BASE_GRAPH
        sisi_tergambar = set()
        for u, daftar_tetangga in graf_tampil.adj.items():
            for v, bobot, coords in daftar_tetangga:
                pasangan = tuple(sorted((u, v)))
                if pasangan not in sisi_tergambar:
                    sisi_tergambar.add(pasangan)
                    folium.PolyLine(
                        coords,
                        color="#64748b",
                        weight=2,
                        opacity=0.45,
                        dash_array="5, 5",
                        tooltip=f"Edge {u} ↔ {v} ({bobot} km)",
                    ).add_to(m)

        for nid, node in graf_tampil.nodes.items():
            folium.CircleMarker(
                location=[node["lat"], node["lon"]],
                radius=4 if node["is_landmark"] else 3,
                color="#0f172a",
                fill=True,
                fill_color="#0284c7",
                fill_opacity=0.8,
                tooltip=f"Vertex: {node['nama']} ({nid})",
            ).add_to(m)

    # 2. Gambar Garis Rute Aktif & Simulasi Posisi Kendaraan
    warna_ruas = ["#10b981", "#2563eb", "#f59e0b", "#8b5cf6", "#ec4899", "#14b8a6"]
    posisi_simulasi = None

    if hasil_aktif and hasil_aktif["ruas"]:
        # Slider simulasi pergerakan kendaraan per ruas
        max_step = len(hasil_aktif["ruas"])
        step_simulasi = st.slider(
            "🚗 Simulasi Pergerakan Kendaraan (Ruas ke-0 = Start):",
            min_value=0,
            max_value=max_step,
            value=max_step,
        )

        for idx, ruas in enumerate(hasil_aktif["ruas"]):
            warna = warna_ruas[idx % len(warna_ruas)]
            aktif_dilewati = idx < step_simulasi
            folium.PolyLine(
                ruas["koordinat"],
                color=warna if aktif_dilewati else "#94a3b8",
                weight=6 if aktif_dilewati else 3,
                opacity=0.92 if aktif_dilewati else 0.4,
                tooltip=f"Ruas {idx + 1}: {ruas['dari_nama']} → {ruas['ke_nama']} ({ruas['jarak_km']} km)",
            ).add_to(m)

        if step_simulasi == 0:
            posisi_simulasi = (
                st.session_state.titik_awal["lat"],
                st.session_state.titik_awal["lon"],
                f"Start: {st.session_state.titik_awal['nama']}",
            )
        else:
            ruas_terakhir = hasil_aktif["ruas"][step_simulasi - 1]
            coord_akhir = ruas_terakhir["koordinat"][-1]
            posisi_simulasi = (
                coord_akhir[0],
                coord_akhir[1],
                f"Posisi Kendaraan: {ruas_terakhir['ke_nama']}",
            )

    # 3. Marker Titik Awal
    if st.session_state.titik_awal:
        awal = st.session_state.titik_awal
        folium.Marker(
            location=[awal["lat"], awal["lon"]],
            popup=f"<b>TITIK AWAL:</b><br>{awal['nama']}",
            tooltip=f"START: {awal['nama']}",
            icon=folium.Icon(color="green", icon="play", prefix="fa"),
        ).add_to(m)

    # 4. Marker Titik Tujuan (Nomor mengikuti urutan kunjungan jika rute sudah dihitung)
    if hasil_aktif:
        for idx, ruas in enumerate(hasil_aktif["ruas"], start=1):
            coord_tujuan = ruas["koordinat"][-1]
            folium.Marker(
                location=coord_tujuan,
                popup=f"<b>Kunjungan #{idx}:</b><br>{ruas['ke_nama']}<br>Jarak ruas: {ruas['jarak_km']} km",
                tooltip=f"#{idx}: {ruas['ke_nama']}",
                icon=folium.Icon(
                    color="red" if mode_rute == "Otomatis (Greedy Algorithm)" else "blue",
                    icon="flag",
                    prefix="fa",
                ),
            ).add_to(m)
    else:
        for idx, t in enumerate(st.session_state.daftar_tujuan, start=1):
            folium.Marker(
                location=[t["lat"], t["lon"]],
                tooltip=f"Input #{idx}: {t['nama']}",
                icon=folium.Icon(color="blue", icon="map-pin", prefix="fa"),
            ).add_to(m)

    # 5. Marker Kendaraan Simulasi
    if posisi_simulasi:
        folium.Marker(
            location=[posisi_simulasi[0], posisi_simulasi[1]],
            tooltip=posisi_simulasi[2],
            icon=folium.Icon(color="orange", icon="car", prefix="fa"),
        ).add_to(m)

    map_output = st_folium(m, width="100%", height=560, key="peta_gorute")

    # Tangkap klik pengguna pada peta OpenStreetMap
    if map_output and map_output.get("last_clicked"):
        clicked = (
            round(map_output["last_clicked"]["lat"], 5),
            round(map_output["last_clicked"]["lng"], 5),
        )
        if clicked != st.session_state.last_click:
            st.session_state.last_click = clicked
            if mode_klik == "Set Titik Awal":
                st.session_state.titik_awal = {
                    "node_id": None,
                    "nama": f"Titik Awal ({clicked[0]}, {clicked[1]})",
                    "lat": clicked[0],
                    "lon": clicked[1],
                }
            else:
                nomor = len(st.session_state.daftar_tujuan) + 1
                st.session_state.daftar_tujuan.append({
                    "node_id": None,
                    "nama": f"Tujuan Kustom #{nomor} ({clicked[0]}, {clicked[1]})",
                    "lat": clicked[0],
                    "lon": clicked[1],
                })
            st.rerun()


with col_hasil:
    if not hasil_aktif:
        st.subheader("📌 Petunjuk Penggunaan")
        st.markdown(
            """
            1. Klik tombol **🚀 Contoh Surabaya** di sidebar kiri untuk langsung mencoba rute multi-tujuan, **atau** klik langsung pada peta OpenStreetMap.
            2. Pilih mode **Sesuai Urutan** vs **Otomatis (Greedy Algorithm)** untuk membandingkan efisiensi jarak tempuh.
            3. Gunakan slider di atas peta untuk menjalankan **simulasi pergerakan kendaraan** tiap ruas.
            """
        )
    else:
        st.subheader(f"📊 Hasil Rute: {hasil_aktif['mode']}")

        m1, m2 = st.columns(2)
        m1.metric("Total Jarak Tempuh", f"{hasil_aktif['total_jarak_km']} km")
        m2.metric("Jumlah Ruas", f"{len(hasil_aktif['ruas'])} Ruas")

        # Perbandingan langsung Greedy vs Sesuai Urutan
        selisih = round(hasil_seq["total_jarak_km"] - hasil_greedy["total_jarak_km"], 3)
        if mode_rute == "Otomatis (Greedy Algorithm)" and selisih > 0:
            persen = round((selisih / hasil_seq["total_jarak_km"]) * 100, 1)
            st.success(
                f"Algoritma **Greedy** menghemat **{selisih} km ({persen}%)** dibanding "
                f"mode Sesuai Urutan ({hasil_seq['total_jarak_km']} km)."
            )
        elif mode_rute == "Sesuai Urutan" and selisih > 0:
            st.warning(
                f"Mode **Otomatis (Greedy)** dapat memperpendek rute ini menjadi "
                f"**{hasil_greedy['total_jarak_km']} km** (hemat {selisih} km)."
            )

        st.markdown("**Urutan Kunjungan Titik Tujuan:**")
        st.info(" ➡️ ".join(hasil_aktif["urutan_kunjungan"]))

        st.markdown("**Rincian Jarak Tiap Ruas (Shortest Path Dijkstra):**")
        for idx, ruas in enumerate(hasil_aktif["ruas"], start=1):
            with st.container(border=True):
                st.markdown(
                    f"**Ruas {idx}:** {ruas['dari_nama']} → {ruas['ke_nama']} "
                    f"(`{ruas['jarak_km']} km`)"
                )
                st.caption(f"Jalur simpul Dijkstra: {' • '.join(ruas['jalur_simpul'])}")

        # ======================================================================
        # PANEL INSPECTOR 6 MATERI PERSIAPAN EAS
        # ======================================================================
        st.divider()
        st.subheader("🎓 Inspector Struktur Data & Algoritma (EAS)")

        tab_graph, tab_greedy, tab_tree, tab_bfs_dfs = st.tabs(
            ["1. Graph & Dijkstra", "2. Greedy Log", "3. Tree", "4. BFS vs DFS"]
        )

        with tab_graph:
            st.write(
                f"**Weighted Graph G = (V, E):** `{working_graph.jumlah_simpul()}` Vertices (Titik) "
                f"dan `{working_graph.jumlah_sisi()}` Edges (Ruas Jalan)."
            )
            bfs_res = bfs_graph(working_graph, start_id)
            semua_terjangkau = all(tid in bfs_res["visited_ids"] for tid in tujuan_ids)
            if semua_terjangkau:
                st.success("Verifikasi BFS: Semua titik tujuan terhubung (Reachable) dari titik awal.")
            else:
                st.error("Verifikasi BFS: Ada titik tujuan yang tidak terjangkau!")

        with tab_greedy:
            st.caption("Langkah pemilihan tujuan terdekat (Nearest Neighbor) pada setiap iterasi:")
            for log in hasil_greedy["log_keputusan"]:
                st.code(log, language="text")

        with tab_tree:
            pohon_rute = bangun_route_tree(hasil_aktif)
            st.caption("Hierarki Rute (Root = Start, Cabang = Tujuan, Daun = Persimpangan Via):")
            st.code(cetak_tree_ascii(pohon_rute), language="text")

        with tab_bfs_dfs:
            pohon_rute = bangun_route_tree(hasil_aktif)
            bfs_res = bfs_graph(working_graph, start_id)
            dfs_res = dfs_graph(working_graph, start_id)

            st.markdown("**Traversal pada Route Tree:**")
            st.write("- **Tree BFS (Level-Order / Queue):** " + " → ".join(bfs_tree(pohon_rute)))
            st.write("- **Tree DFS (Pre-Order / Rekursi):** " + " → ".join(dfs_tree(pohon_rute)))

            st.markdown("**Traversal pada Road Graph:**")
            st.write("- **Graph BFS (Melebar per hop):** " + " → ".join(bfs_res["urutan"]))
            st.write("- **Graph DFS (Mendalam per cabang):** " + " → ".join(dfs_res))