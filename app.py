import time

import altair as alt
import folium
from folium.plugins import AntPath
import pandas as pd
import pydeck as pdk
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
    render_graph_svg,
    render_tree_svg,
    rute_greedy,
    rute_sesuai_urutan,
)

st.set_page_config(
    page_title="GoRute Surabaya — Navigasi Multi-Tujuan",
    page_icon="🗺️",
    layout="wide",
)

# Styling ringan bernuansa neo-brutalist akademik yang bersih
st.markdown(
    """
    <style>
    .hero-badge {
        display: inline-block;
        background: #facc15;
        color: #0f172a;
        border: 2px solid #0f172a;
        border-radius: 6px;
        padding: 3px 10px;
        font-size: 0.78rem;
        font-weight: 800;
        margin-bottom: 6px;
    }
    .route-pill {
        display: inline-block;
        background: #f8fafc;
        border: 1.5px solid #0f172a;
        border-radius: 999px;
        padding: 4px 11px;
        margin: 2px 3px;
        font-size: 0.84rem;
        font-weight: 600;
        color: #0f172a;
    }
    .route-pill-start {
        background: #fef08a;
    }
    .route-pill-dest {
        background: #fbcfe8;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.45rem !important;
        line-height: 1.2 !important;
    }
    [data-testid="stSidebar"] button {
        padding: 0.28rem 0.45rem !important;
        font-size: 0.84rem !important;
        min-height: 2rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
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

    g.tambah_banyak_sisi(ruas_jalan, dua_arah=True)
    return g


BASE_GRAPH = inisialisasi_graph_surabaya()

# Inisialisasi Session State
if "titik_awal" not in st.session_state:
    st.session_state.titik_awal = None
if "daftar_tujuan" not in st.session_state:
    st.session_state.daftar_tujuan = []
if "last_click" not in st.session_state:
    st.session_state.last_click = None
if "step_simulasi" not in st.session_state:
    st.session_state.step_simulasi = None
if "animasi_aktif" not in st.session_state:
    st.session_state.animasi_aktif = False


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
    st.session_state.step_simulasi = 4
    st.session_state.animasi_aktif = False


def reset_semua():
    st.session_state.titik_awal = None
    st.session_state.daftar_tujuan = []
    st.session_state.last_click = None
    st.session_state.step_simulasi = None
    st.session_state.animasi_aktif = False


def tambah_tujuan_unik(item: dict) -> tuple[bool, str]:
    """Menambahkan tujuan jika belum sama dengan titik awal atau daftar tujuan."""
    awal = st.session_state.titik_awal
    if awal and item.get("node_id") and awal.get("node_id") == item["node_id"]:
        return False, "Lokasi tujuan tidak boleh sama dengan Titik Awal."
    for existing in st.session_state.daftar_tujuan:
        if item.get("node_id") and existing.get("node_id") == item["node_id"]:
            return False, f"'{item['nama']}' sudah ada dalam daftar tujuan."
    st.session_state.daftar_tujuan.append(item)
    st.session_state.step_simulasi = len(st.session_state.daftar_tujuan)
    st.session_state.animasi_aktif = False
    return True, ""


def _render_numbered_icon(label: str, bg_color: str, text_color: str = "#0f172a") -> folium.DivIcon:
    return folium.DivIcon(
        icon_size=(28, 28),
        icon_anchor=(14, 14),
        html=(
            f'<div style="width:28px;height:28px;border-radius:50%;'
            f'background:{bg_color};border:2.5px solid #0f172a;'
            f'color:{text_color};font-weight:800;font-size:12px;'
            f'display:flex;align-items:center;justify-content:center;'
            f'box-shadow:0 2px 6px rgba(0,0,0,0.3);">{label}</div>'
        ),
    )


def _buat_peta_folium(
    graf_tampil: Graph,
    tampilkan_jaringan: bool,
    pakai_antpath: bool,
    hasil_aktif: dict | None,
    hasil_seq: dict | None,
    hasil_greedy: dict | None,
    mode_rute: str,
    step_simulasi: int,
) -> folium.Map:
    m = folium.Map(location=[-7.275, 112.745], zoom_start=12, tiles="OpenStreetMap")

    # 1. Gambar Jaringan Graph Dasar (Vertices & Edges)
    if tampilkan_jaringan:
        for u, v, bobot, coords in graf_tampil.daftar_sisi_unik():
            folium.PolyLine(
                coords,
                color="#64748b",
                weight=2.2,
                opacity=0.45,
                dash_array="5, 5",
                tooltip=f"Edge {u} ↔ {v} ({bobot} km)",
            ).add_to(m)

        for nid, node in graf_tampil.nodes.items():
            folium.CircleMarker(
                location=[node["lat"], node["lon"]],
                radius=6 if node["is_landmark"] else 4,
                color="#0f172a",
                weight=1.8,
                fill=True,
                fill_color="#ffffff" if node["is_landmark"] else "#cbd5e1",
                fill_opacity=0.95,
                tooltip=f"Klik untuk pilih: {node['nama']} ({nid})",
            ).add_to(m)

    # 2. Gambar Garis Rute
    warna_ruas = ["#10b981", "#2563eb", "#f59e0b", "#8b5cf6", "#ec4899", "#14b8a6"]
    posisi_simulasi = None

    if mode_rute == "Bandingkan Keduanya" and hasil_seq and hasil_greedy:
        # Gambar rute Sesuai Urutan (putus-putus oranye)
        for idx, ruas in enumerate(hasil_seq["ruas"], start=1):
            if ruas["koordinat"]:
                folium.PolyLine(
                    ruas["koordinat"],
                    color="#f97316",
                    weight=4.5,
                    opacity=0.75,
                    dash_array="8, 6",
                    tooltip=f"[Sesuai Urutan] Ruas {idx}: {ruas['dari_nama']} → {ruas['ke_nama']} ({ruas['jarak_km']} km)",
                ).add_to(m)
        # Gambar rute Greedy (solid/AntPath hijau)
        for idx, ruas in enumerate(hasil_greedy["ruas"], start=1):
            if ruas["koordinat"]:
                if pakai_antpath:
                    AntPath(
                        ruas["koordinat"],
                        color="#059669",
                        pulse_color="#a7f3d0",
                        weight=5.5,
                        delay=900,
                        tooltip=f"[Greedy] Ruas {idx}: {ruas['dari_nama']} → {ruas['ke_nama']} ({ruas['jarak_km']} km)",
                    ).add_to(m)
                else:
                    folium.PolyLine(
                        ruas["koordinat"],
                        color="#059669",
                        weight=5.5,
                        opacity=0.92,
                        tooltip=f"[Greedy] Ruas {idx}: {ruas['dari_nama']} → {ruas['ke_nama']} ({ruas['jarak_km']} km)",
                    ).add_to(m)
    elif hasil_aktif and hasil_aktif["ruas"]:
        for idx, ruas in enumerate(hasil_aktif["ruas"]):
            warna = warna_ruas[idx % len(warna_ruas)]
            aktif_dilewati = idx < step_simulasi
            if ruas["koordinat"]:
                if aktif_dilewati and pakai_antpath:
                    AntPath(
                        ruas["koordinat"],
                        color=warna,
                        pulse_color="#ffffff",
                        weight=6,
                        delay=850,
                        tooltip=f"Ruas {idx + 1}: {ruas['dari_nama']} → {ruas['ke_nama']} ({ruas['jarak_km']} km)",
                    ).add_to(m)
                else:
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
            ruas_terakhir = hasil_aktif["ruas"][min(step_simulasi, len(hasil_aktif["ruas"])) - 1]
            coord_akhir = ruas_terakhir["koordinat"][-1]
            posisi_simulasi = (
                coord_akhir[0],
                coord_akhir[1],
                f"Posisi Kurir (Ruas #{step_simulasi}): {ruas_terakhir['ke_nama']}",
            )

    # 3. Marker Titik Awal
    if st.session_state.titik_awal:
        awal = st.session_state.titik_awal
        folium.Marker(
            location=[awal["lat"], awal["lon"]],
            popup=f"<b>TITIK AWAL:</b><br>{awal['nama']}",
            tooltip=f"START: {awal['nama']}",
            icon=_render_numbered_icon("S", "#facc15"),
        ).add_to(m)

    # 4. Marker Titik Tujuan
    if hasil_aktif and hasil_aktif["ruas"]:
        for idx, ruas in enumerate(hasil_aktif["ruas"], start=1):
            coord_tujuan = ruas["koordinat"][-1]
            bg = "#f472b6" if mode_rute != "Sesuai Urutan" else "#93c5fd"
            folium.Marker(
                location=coord_tujuan,
                popup=(
                    f"<b>Kunjungan #{idx}:</b><br>{ruas['ke_nama']}<br>"
                    f"Jarak ruas: {ruas['jarak_km']} km<br>"
                    f"Kumulatif: {ruas['jarak_kumulatif_km']} km"
                ),
                tooltip=f"#{idx}: {ruas['ke_nama']} ({ruas['jarak_km']} km)",
                icon=_render_numbered_icon(str(idx), bg),
            ).add_to(m)
    else:
        for idx, t in enumerate(st.session_state.daftar_tujuan, start=1):
            folium.Marker(
                location=[t["lat"], t["lon"]],
                tooltip=f"Input #{idx}: {t['nama']}",
                icon=_render_numbered_icon(str(idx), "#fbcfe8"),
            ).add_to(m)

    # 5. Marker Kendaraan Simulasi
    if posisi_simulasi and mode_rute != "Bandingkan Keduanya":
        folium.Marker(
            location=[posisi_simulasi[0], posisi_simulasi[1]],
            tooltip=posisi_simulasi[2],
            icon=folium.Icon(color="orange", icon="car", prefix="fa"),
        ).add_to(m)

    return m


def _render_peta_3d(
    graf_tampil: Graph,
    hasil_aktif: dict | None,
    step_simulasi: int,
    pitch: int = 52,
):
    """Menampilkan visualisasi 3D interaktif rute & menara titik lokasi dengan PyDeck."""
    layers = []

    # Layer jaringan jalan dasar
    edge_rows = []
    for u, v, bobot, coords in graf_tampil.daftar_sisi_unik():
        edge_rows.append(
            {
                "name": f"{u} ↔ {v} ({bobot} km)",
                "path": [[pt[1], pt[0]] for pt in coords],
            }
        )
    layers.append(
        pdk.Layer(
            "PathLayer",
            data=edge_rows,
            get_path="path",
            get_color=[148, 163, 184, 120],
            width_scale=12,
            width_min_pixels=2,
            pickable=True,
        )
    )

    node_rows = [
        {"name": n["nama"], "pos": [n["lon"], n["lat"]]}
        for n in graf_tampil.nodes.values()
    ]
    layers.append(
        pdk.Layer(
            "ScatterplotLayer",
            data=node_rows,
            get_position="pos",
            get_fill_color=[59, 130, 246, 180],
            get_radius=120,
            pickable=True,
        )
    )

    # Layer rute 3D aktif + menara kolom 3D untuk urutan kunjungan
    warna_rgb = [
        [16, 185, 129],
        [37, 99, 235],
        [245, 158, 11],
        [139, 92, 246],
        [236, 72, 153],
        [20, 184, 166],
    ]
    column_rows = []

    if st.session_state.titik_awal:
        awal = st.session_state.titik_awal
        column_rows.append(
            {
                "name": f"START: {awal['nama']}",
                "label": "START",
                "pos": [awal["lon"], awal["lat"]],
                "label_pos": [awal["lon"], awal["lat"], 980],
                "elevation": 900,
                "color": [250, 204, 21, 235],
            }
        )

    if hasil_aktif and hasil_aktif["ruas"]:
        route_rows = []
        for idx, ruas in enumerate(hasil_aktif["ruas"]):
            aktif = idx < step_simulasi
            rgb = warna_rgb[idx % len(warna_rgb)] if aktif else [148, 163, 184]
            alpha = 240 if aktif else 90
            # Sedikit elevasi bertingkat di PathLayer 3D agar jalur terlihat melayang jelas
            z_elev = 45 + idx * 20
            route_rows.append(
                {
                    "name": f"Ruas {idx + 1}: {ruas['dari_nama']} → {ruas['ke_nama']} ({ruas['jarak_km']} km)",
                    "path": [[pt[1], pt[0], z_elev] for pt in ruas["koordinat"]],
                    "color": rgb + [alpha],
                }
            )
            dest_pt = ruas["koordinat"][-1]
            elev = 450 + (idx + 1) * 260
            column_rows.append(
                {
                    "name": f"Tujuan #{idx + 1}: {ruas['ke_nama']} ({ruas['jarak_km']} km)",
                    "label": f"#{idx + 1}",
                    "pos": [dest_pt[1], dest_pt[0]],
                    "label_pos": [dest_pt[1], dest_pt[0], elev + 90],
                    "elevation": elev,
                    "color": [244, 114, 182, 230] if aktif else [148, 163, 184, 160],
                }
            )

        layers.append(
            pdk.Layer(
                "PathLayer",
                data=route_rows,
                get_path="path",
                get_color="color",
                width_scale=22,
                width_min_pixels=5,
                pickable=True,
            )
        )

        # Posisi kendaraan 3D
        if step_simulasi > 0:
            ruas_k = hasil_aktif["ruas"][min(step_simulasi, len(hasil_aktif["ruas"])) - 1]
            c_end = ruas_k["koordinat"][-1]
            layers.append(
                pdk.Layer(
                    "ScatterplotLayer",
                    data=[{"name": f"🚗 Posisi Kurir: {ruas_k['ke_nama']}", "pos": [c_end[1], c_end[0]]}],
                    get_position="pos",
                    get_fill_color=[249, 115, 22, 255],
                    get_radius=280,
                    pickable=True,
                )
            )

    if column_rows:
        layers.append(
            pdk.Layer(
                "ColumnLayer",
                data=column_rows,
                get_position="pos",
                get_elevation="elevation",
                elevation_scale=1,
                radius=150,
                get_fill_color="color",
                pickable=True,
                auto_highlight=True,
            )
        )
        layers.append(
            pdk.Layer(
                "TextLayer",
                data=column_rows,
                get_position="label_pos",
                get_text="label",
                get_color=[15, 23, 42, 255],
                get_size=16,
                get_alignment_baseline="'bottom'",
            )
        )

    view_state = pdk.ViewState(
        latitude=-7.278,
        longitude=112.742,
        zoom=11.7,
        pitch=pitch,
        bearing=-18,
    )
    deck = pdk.Deck(
        layers=layers,
        initial_view_state=view_state,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip={"text": "{name}"},
    )
    st.pydeck_chart(deck, use_container_width=True, height=540)


# ==============================================================================
# HEADER UTAMA
# ==============================================================================
st.markdown('<span class="hero-badge">Struktur Data dan Analisa Algoritma (EC234303)</span>', unsafe_allow_html=True)
st.title("🗺️ GoRute Surabaya — Navigasi Multi-Tujuan")
st.caption(
    "Satu titik awal, beberapa titik tujuan. Aplikasi menentukan jalur jalan raya terpendek (Dijkstra) "
    "serta membandingkan urutan kunjungan **Sesuai Urutan** vs **Otomatis (Greedy Algorithm)**."
)

# ==============================================================================
# SIDEBAR: KONTROL INPUT TITIK & PILIHAN ALGORITMA
# ==============================================================================
with st.sidebar:
    st.header("⚙️ Kontrol Navigasi")

    col_demo, col_reset = st.columns(2)
    with col_demo:
        if st.button("🚀 Contoh", use_container_width=True, help="Muat skenario Contoh Surabaya"):
            muat_contoh_surabaya()
            st.rerun()
    with col_reset:
        if st.button("🔄 Ulang", use_container_width=True, help="Reset seluruh titik"):
            reset_semua()
            st.rerun()

    st.divider()
    st.subheader("1. Pilih Lokasi di Peta / Daftar")

    mode_klik = st.radio(
        "Saat klik langsung pada peta:",
        ["Set Titik Awal", "Tambah Titik Tujuan"],
        horizontal=True,
    )
    st.caption("Klik dekat ikon node untuk memilih landmark, atau klik bebas untuk membuat titik kustom.")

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
        if st.button("Set Awal", use_container_width=True) and pilihan_preset != "-- Pilih Lokasi --":
            node = landmark_dict[pilihan_preset]
            st.session_state.titik_awal = {
                "node_id": node["id"],
                "nama": node["nama"],
                "lat": node["lat"],
                "lon": node["lon"],
            }
            st.session_state.animasi_aktif = False
            st.rerun()
    with col_add2:
        if st.button("+ Tujuan", use_container_width=True) and pilihan_preset != "-- Pilih Lokasi --":
            node = landmark_dict[pilihan_preset]
            ok, msg = tambah_tujuan_unik(
                {
                    "node_id": node["id"],
                    "nama": node["nama"],
                    "lat": node["lat"],
                    "lon": node["lon"],
                }
            )
            if not ok:
                st.warning(msg)
            else:
                st.rerun()

    st.divider()
    st.subheader("2. Daftar Titik Perjalanan")

    if st.session_state.titik_awal:
        st.success(f"**START:** {st.session_state.titik_awal['nama']}")
    else:
        st.info("Pilih **1 Titik Awal** dan **≥ 2 Titik Tujuan**.")

    if st.session_state.daftar_tujuan:
        for i, tujuan in enumerate(st.session_state.daftar_tujuan):
            c1, c2, c3, c4 = st.columns([5.2, 1.5, 1.5, 1.5])
            c1.markdown(f"**{i + 1}.** {tujuan['nama']}")
            if c2.button("▲", key=f"up_{i}", use_container_width=True, help="Naikkan urutan") and i > 0:
                lst = st.session_state.daftar_tujuan
                lst[i], lst[i - 1] = lst[i - 1], lst[i]
                st.rerun()
            if c3.button("▼", key=f"dn_{i}", use_container_width=True, help="Turunkan urutan") and i < len(st.session_state.daftar_tujuan) - 1:
                lst = st.session_state.daftar_tujuan
                lst[i], lst[i + 1] = lst[i + 1], lst[i]
                st.rerun()
            if c4.button("✕", key=f"del_{i}", use_container_width=True, help="Hapus tujuan"):
                st.session_state.daftar_tujuan.pop(i)
                st.session_state.step_simulasi = max(0, len(st.session_state.daftar_tujuan))
                st.rerun()

        if len(st.session_state.daftar_tujuan) == 1:
            st.warning("Tambahkan minimal 1 tujuan lagi agar multi-tujuan (>1) dan Greedy optimal.")
    else:
        st.caption("Belum ada titik tujuan ditambahkan.")

    st.divider()
    st.subheader("3. Cara Menjalankan Rute")
    mode_rute = st.radio(
        "Pilih Mode Algoritma:",
        ["Otomatis (Greedy Algorithm)", "Sesuai Urutan", "Bandingkan Keduanya"],
    )

    st.divider()
    st.subheader("4. Pengaturan Visual Peta")
    tampilan_peta = st.radio(
        "Mode Tampilan Peta:",
        ["Peta 2D (OpenStreetMap)", "Visualisasi 3D (PyDeck)"],
        horizontal=True,
    )
    tampilkan_jaringan = st.checkbox("Tampilkan Jaringan Graph Jalan", value=True)
    pakai_antpath = st.checkbox("Animasi Aliran Rute (AntPath)", value=True)


# ==============================================================================
# PROSES PERHITUNGAN GRAPH, DIJKSTRA, GREEDY, TREE, BFS & DFS
# ==============================================================================
hasil_seq = None
hasil_greedy = None
hasil_aktif = None
working_graph = None
start_id = None
tujuan_ids: list[str] = []

if st.session_state.titik_awal and len(st.session_state.daftar_tujuan) >= 1:
    working_graph = BASE_GRAPH.kloning()

    awal = st.session_state.titik_awal
    if awal.get("node_id") in working_graph.nodes:
        start_id = awal["node_id"]
    else:
        start_id = "CUSTOM_START"
        working_graph.hubungkan_titik_kustom(start_id, awal["nama"], awal["lat"], awal["lon"])

    for idx, t in enumerate(st.session_state.daftar_tujuan, start=1):
        if t.get("node_id") in working_graph.nodes:
            tujuan_ids.append(t["node_id"])
        else:
            cid = f"CUSTOM_DEST_{idx}"
            working_graph.hubungkan_titik_kustom(cid, t["nama"], t["lat"], t["lon"])
            tujuan_ids.append(cid)

    hasil_seq = rute_sesuai_urutan(working_graph, start_id, tujuan_ids)
    hasil_greedy = rute_greedy(working_graph, start_id, tujuan_ids)
    if mode_rute == "Sesuai Urutan":
        hasil_aktif = hasil_seq
    else:
        hasil_aktif = hasil_greedy


# ==============================================================================
# TAB NAVIGASI UTAMA (TERINSPIRASI STRUKTUR PROYEK EAS)
# ==============================================================================
tab_simulasi, tab_compare, tab_graph, tab_tree, tab_dijkstra = st.tabs(
    [
        "🗺️ Simulasi Navigasi",
        "⚖️ Bandingkan Mode",
        "🕸️ Graph & BFS/DFS",
        "🌳 Route Tree",
        "⚡ Dijkstra & Greedy Log",
    ]
)

with tab_simulasi:
    col_peta, col_hasil = st.columns([1.28, 1.05], gap="medium")

    with col_peta:
        max_step = len(hasil_aktif["ruas"]) if (hasil_aktif and hasil_aktif["ruas"]) else 0
        if st.session_state.step_simulasi is None or st.session_state.step_simulasi > max_step:
            st.session_state.step_simulasi = max_step

        if max_step > 0 and mode_rute != "Bandingkan Keduanya":
            c_play, c_reset_sim, c_slider = st.columns([1.25, 1.15, 2.8])
            with c_play:
                if st.button("▶ Putar", use_container_width=True):
                    st.session_state.step_simulasi = 0
                    st.session_state.animasi_aktif = True
                    st.rerun()
            with c_reset_sim:
                if st.button("⏮ Awal", use_container_width=True):
                    st.session_state.animasi_aktif = False
                    st.session_state.step_simulasi = 0
                    st.rerun()
            with c_slider:
                step_val = st.slider(
                    "Progres Perjalanan Kurir (Ruas ke-0 = Start):",
                    min_value=0,
                    max_value=max_step,
                    value=st.session_state.step_simulasi,
                )
                if not st.session_state.animasi_aktif:
                    st.session_state.step_simulasi = step_val

        step_aktif = st.session_state.step_simulasi or 0

        if tampilan_peta == "Visualisasi 3D (PyDeck)":
            pitch_val = st.slider("Sudut Kemiringan Kamera 3D (Pitch °):", 15, 65, 52)
            _render_peta_3d(
                working_graph if working_graph else BASE_GRAPH,
                hasil_aktif,
                step_aktif,
                pitch=pitch_val,
            )
            st.caption(
                "Visualisasi 3D (PyDeck): Menara kuning = Titik Awal, menara pink = Titik Tujuan "
                "(ketinggian meningkat sesuai urutan kunjungan), garis 3D = rute jalan raya."
            )
        else:
            m = _buat_peta_folium(
                working_graph if working_graph else BASE_GRAPH,
                tampilkan_jaringan,
                pakai_antpath,
                hasil_aktif,
                hasil_seq,
                hasil_greedy,
                mode_rute,
                step_aktif,
            )
            map_output = st_folium(m, width="100%", height=550, key="peta_gorute")

            # Tangkap klik pengguna pada peta (auto-snap ke landmark terdekat jika <= 0.45 km)
            if map_output and map_output.get("last_clicked"):
                clicked = (
                    round(map_output["last_clicked"]["lat"], 5),
                    round(map_output["last_clicked"]["lng"], 5),
                )
                if clicked != st.session_state.last_click:
                    st.session_state.last_click = clicked
                    snap_id = BASE_GRAPH.cari_simpul_terdekat(clicked[0], clicked[1], maks_jarak_km=0.45)
                    if snap_id:
                        node = BASE_GRAPH.nodes[snap_id]
                        pilihan = {
                            "node_id": node["id"],
                            "nama": node["nama"],
                            "lat": node["lat"],
                            "lon": node["lon"],
                        }
                    else:
                        nomor = len(st.session_state.daftar_tujuan) + 1
                        pilihan = {
                            "node_id": None,
                            "nama": (
                                f"Titik Awal ({clicked[0]}, {clicked[1]})"
                                if mode_klik == "Set Titik Awal"
                                else f"Tujuan Kustom #{nomor} ({clicked[0]}, {clicked[1]})"
                            ),
                            "lat": clicked[0],
                            "lon": clicked[1],
                        }

                    if mode_klik == "Set Titik Awal":
                        st.session_state.titik_awal = pilihan
                        st.session_state.animasi_aktif = False
                        st.rerun()
                    else:
                        ok, msg = tambah_tujuan_unik(pilihan)
                        if not ok:
                            st.toast(msg, icon="⚠️")
                        else:
                            st.rerun()

            st.caption(
                "🟡 `S` = Titik Awal (Jemput) • 🩷/🔵 `1..N` = Titik Tujuan (Antar) • "
                "Data peta © kontributor OpenStreetMap • Rute jalan nyata: OSRM"
            )

    with col_hasil:
        if not hasil_aktif or not hasil_aktif["ruas"]:
            st.subheader("📌 Coba Sendiri")
            st.markdown(
                """
                1. Klik satu lokasi di peta (atau pilih dari sidebar) sebagai **Titik Awal**.
                2. Klik **dua atau lebih** lokasi lain sebagai **Titik Tujuan**.
                3. Atau langsung klik tombol **🚀 Contoh** di sidebar kiri untuk mencoba skenario rute multi-tujuan!
                4. Bandingkan mode **Sesuai Urutan** vs **Otomatis (Greedy Algorithm)**, lalu aktifkan **Visualisasi 3D (PyDeck)** untuk melihat rute dalam 3D.
                """
            )
        else:
            judul_mode = (
                "Perbandingan (Hijau = Greedy, Oranye Putus = Sesuai Urutan)"
                if mode_rute == "Bandingkan Keduanya"
                else hasil_aktif["mode"]
            )
            st.subheader(f"📊 Hasil Rute: {judul_mode}")

            if mode_rute == "Bandingkan Keduanya":
                c1, c2, c3 = st.columns(3)
                c1.metric("Sesuai Urutan", f"{hasil_seq['total_jarak_km']} km")
                c2.metric("Greedy (Otomatis)", f"{hasil_greedy['total_jarak_km']} km")
                selisih_cmp = round(hasil_seq["total_jarak_km"] - hasil_greedy["total_jarak_km"], 3)
                c3.metric("Selisih Hemat", f"{selisih_cmp} km")
            else:
                m1, m2 = st.columns(2)
                m1.metric("Total Jarak Tempuh", f"{hasil_aktif['total_jarak_km']} km")
                m2.metric("Jumlah Ruas", f"{len(hasil_aktif['ruas'])} Ruas")

                selisih = round(hasil_seq["total_jarak_km"] - hasil_greedy["total_jarak_km"], 3)
                if hasil_seq["total_jarak_km"] > 0 and selisih > 0:
                    persen = round((selisih / hasil_seq["total_jarak_km"]) * 100, 1)
                    if mode_rute == "Otomatis (Greedy Algorithm)":
                        st.success(
                            f"Algoritma **Greedy** menghemat **{selisih} km ({persen}%)** dibanding "
                            f"mode Sesuai Urutan ({hasil_seq['total_jarak_km']} km)."
                        )
                    else:
                        st.warning(
                            f"Mode **Otomatis (Greedy)** dapat memperpendek rute ini menjadi "
                            f"**{hasil_greedy['total_jarak_km']} km** (hemat {selisih} km / {persen}%)."
                        )
                elif selisih == 0:
                    st.info("Pada urutan ini, jarak mode **Sesuai Urutan** sama dengan **Greedy**.")

            # Status posisi kurir pada simulasi saat ini
            if mode_rute != "Bandingkan Keduanya":
                if step_aktif == 0:
                    st.info(f"🚗 **Status Kurir:** Siap berangkat dari **{st.session_state.titik_awal['nama']}** (0 km).")
                else:
                    r_now = hasil_aktif["ruas"][min(step_aktif, len(hasil_aktif["ruas"])) - 1]
                    st.info(
                        f"🚗 **Status Kurir (Langkah {step_aktif}/{len(hasil_aktif['ruas'])}):** "
                        f"Tiba di **{r_now['ke_nama']}** • Jarak kumulatif: **{r_now['jarak_kumulatif_km']} km**."
                    )

            st.markdown("**Urutan Kunjungan Titik Tujuan:**")
            pills_html = []
            for idx_u, nama_u in enumerate(hasil_aktif["urutan_kunjungan"]):
                if idx_u == 0:
                    pills_html.append(f'<span class="route-pill route-pill-start">S · {nama_u}</span>')
                else:
                    pills_html.append(f'<span class="route-pill route-pill-dest">#{idx_u} · {nama_u}</span>')
            st.markdown(" ➡️ ".join(pills_html), unsafe_allow_html=True)

            st.markdown("**Rincian Jarak Tiap Ruas (Shortest Path Dijkstra):**")
            for idx, ruas in enumerate(hasil_aktif["ruas"], start=1):
                with st.container(border=True):
                    st.markdown(
                        f"**Ruas {idx}:** {ruas['dari_nama']} → {ruas['ke_nama']} "
                        f"(`{ruas['jarak_km']} km` • Kumulatif `{ruas['jarak_kumulatif_km']} km`)"
                    )
                    st.caption(f"Jalur simpul Dijkstra: {' • '.join(ruas['jalur_simpul'])}")


with tab_compare:
    st.subheader("⚖️ Perbandingan: Sesuai Urutan vs Otomatis (Greedy Algorithm)")
    if not hasil_seq or not hasil_greedy or not hasil_seq["ruas"]:
        st.info("Pilih titik awal dan minimal satu titik tujuan (atau klik **🚀 Contoh**) untuk melihat perbandingan.")
    else:
        col_s, col_g = st.columns(2, gap="large")
        with col_s:
            st.markdown("### 1️⃣ Sesuai Urutan")
            st.metric("Total Jarak Tempuh", f"{hasil_seq['total_jarak_km']} km")
            st.info(" ➡️ ".join(hasil_seq["urutan_kunjungan"]))
            df_seq = pd.DataFrame(
                [
                    {
                        "Ruas": f"Ruas {i}",
                        "Dari": r["dari_nama"],
                        "Ke": r["ke_nama"],
                        "Jarak (km)": r["jarak_km"],
                        "Kumulatif (km)": r["jarak_kumulatif_km"],
                    }
                    for i, r in enumerate(hasil_seq["ruas"], start=1)
                ]
            )
            st.dataframe(df_seq, use_container_width=True, hide_index=True)

        with col_g:
            st.markdown("### 2️⃣ Otomatis (Greedy Algorithm)")
            selisih = round(hasil_seq["total_jarak_km"] - hasil_greedy["total_jarak_km"], 3)
            persen = (
                round((selisih / hasil_seq["total_jarak_km"]) * 100, 1)
                if hasil_seq["total_jarak_km"] > 0
                else 0.0
            )
            st.metric(
                "Total Jarak Tempuh",
                f"{hasil_greedy['total_jarak_km']} km",
                delta=f"-{selisih} km (-{persen}%)" if selisih > 0 else "0 km",
                delta_color="normal",
            )
            st.success(" ➡️ ".join(hasil_greedy["urutan_kunjungan"]))
            df_greedy = pd.DataFrame(
                [
                    {
                        "Ruas": f"Ruas {i}",
                        "Dari": r["dari_nama"],
                        "Ke": r["ke_nama"],
                        "Jarak (km)": r["jarak_km"],
                        "Kumulatif (km)": r["jarak_kumulatif_km"],
                    }
                    for i, r in enumerate(hasil_greedy["ruas"], start=1)
                ]
            )
            st.dataframe(df_greedy, use_container_width=True, hide_index=True)

        # Grafik Perbandingan Jarak Tiap Ruas
        st.markdown("### 📈 Grafik Perbandingan Jarak Tiap Ruas (km)")
        chart_rows = []
        for i, r in enumerate(hasil_seq["ruas"], start=1):
            chart_rows.append({"Ruas": f"Ruas {i}", "Mode": "Sesuai Urutan", "Jarak (km)": r["jarak_km"]})
        for i, r in enumerate(hasil_greedy["ruas"], start=1):
            chart_rows.append({"Ruas": f"Ruas {i}", "Mode": "Otomatis (Greedy)", "Jarak (km)": r["jarak_km"]})

        df_chart = pd.DataFrame(chart_rows)
        chart = (
            alt.Chart(df_chart)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Ruas:N", title="Segmen Perjalanan"),
                y=alt.Y("Jarak (km):Q", title="Jarak Ruas (km)"),
                color=alt.Color(
                    "Mode:N",
                    scale=alt.Scale(
                        domain=["Sesuai Urutan", "Otomatis (Greedy)"],
                        range=["#f97316", "#10b981"],
                    ),
                ),
                xOffset="Mode:N",
                tooltip=["Ruas", "Mode", "Jarak (km)"],
            )
            .properties(height=320)
        )
        st.altair_chart(chart, use_container_width=True)


with tab_graph:
    st.subheader("🕸️ Struktur Weighted Graph G = (V, E) & Traversal (BFS vs DFS)")
    graf_vis = working_graph if working_graph else BASE_GRAPH
    active_paths = [r["jalur_simpul_ids"] for r in hasil_aktif["ruas"]] if hasil_aktif else None
    dest_order = (
        {r["ke_id"]: idx for idx, r in enumerate(hasil_aktif["ruas"], start=1)}
        if hasil_aktif
        else {}
    )
    svg_graph = render_graph_svg(graf_vis, active_paths=active_paths, start_id=start_id, dest_order_map=dest_order)
    st.markdown(svg_graph, unsafe_allow_html=True)

    st.write(
        f"**Weighted Graph G = (V, E):** `{graf_vis.jumlah_simpul()}` Vertices (Titik Lokasi) "
        f"dan `{graf_vis.jumlah_sisi()}` Edges (Ruas Jalan Raya OSRM)."
    )

    if start_id and tujuan_ids:
        bfs_res = bfs_graph(graf_vis, start_id)
        dfs_res = dfs_graph(graf_vis, start_id)
        semua_terjangkau = all(tid in bfs_res["visited_ids"] for tid in tujuan_ids)
        if semua_terjangkau:
            st.success("Verifikasi BFS: Semua titik tujuan terhubung (Reachable) dari titik awal.")
        else:
            st.error("Verifikasi BFS: Ada titik tujuan yang tidak terjangkau!")

        c_b, c_d = st.columns(2)
        with c_b:
            st.markdown("**Graph BFS (Melebar per Hop / Queue FIFO):**")
            st.info(" → ".join(bfs_res["urutan"]))
        with c_d:
            st.markdown("**Graph DFS (Mendalam per Cabang / Rekursi):**")
            st.info(" → ".join(dfs_res))

    with st.expander("Lihat Adjacency List Graph Surabaya"):
        adj_rows = []
        for nid, tetangga in graf_vis.adj.items():
            adj_rows.append(
                {
                    "Simpul (ID)": nid,
                    "Nama Lokasi": graf_vis.nodes[nid]["nama"],
                    "Tetangga & Bobot (km)": ", ".join(f"{t[0]} ({t[1]} km)" for t in tetangga),
                }
            )
        st.dataframe(pd.DataFrame(adj_rows), use_container_width=True, hide_index=True)


with tab_tree:
    st.subheader("🌳 Hierarki Route Tree & Traversal (BFS vs DFS Tree)")
    if not hasil_aktif or not hasil_aktif["ruas"]:
        st.info("Buat rute terlebih dahulu untuk membentuk Route Tree.")
    else:
        pohon_rute = bangun_route_tree(hasil_aktif)
        svg_tree = render_tree_svg(pohon_rute)
        st.markdown(svg_tree, unsafe_allow_html=True)

        col_t1, col_t2 = st.columns(2)
        with col_t1:
            st.markdown("**Representasi ASCII Route Tree:**")
            st.code(cetak_tree_ascii(pohon_rute), language="text")
        with col_t2:
            st.markdown("**Traversal pada Route Tree:**")
            st.write("**1. Tree BFS (Level-Order / Queue):**")
            st.info(" → ".join(bfs_tree(pohon_rute)))
            st.write("**2. Tree DFS (Pre-Order / Rekursi):**")
            st.info(" → ".join(dfs_tree(pohon_rute)))


with tab_dijkstra:
    st.subheader("⚡ Step-by-Step Shortest Path Dijkstra & Log Keputusan Greedy")
    if not hasil_aktif or not hasil_aktif["ruas"]:
        st.info("Buat rute terlebih dahulu untuk melihat jejak perhitungan Dijkstra dan Greedy.")
    else:
        col_dj, col_gr = st.columns(2, gap="large")
        with col_dj:
            st.markdown("### Jejak Eksekusi Dijkstra (Min-Heap Priority Queue)")
            opsi_ruas = [
                f"Ruas {i}: {r['dari_nama']} → {r['ke_nama']} ({r['jarak_km']} km)"
                for i, r in enumerate(hasil_aktif["ruas"], start=1)
            ]
            pilih_idx = st.selectbox(
                "Pilih Ruas untuk Inspeksi Langkah Dijkstra:",
                range(len(opsi_ruas)),
                format_func=lambda i: opsi_ruas[i],
            )
            ruas_dipilih = hasil_aktif["ruas"][pilih_idx]
            st.caption(f"Jalur Terpendek: **{' → '.join(ruas_dipilih['jalur_simpul'])}**")
            df_jejak = pd.DataFrame(ruas_dipilih["jejak_dijkstra"])
            st.dataframe(df_jejak, use_container_width=True, hide_index=True)

        with col_gr:
            st.markdown("### Log Keputusan Greedy (Nearest Neighbor)")
            st.caption("Pada setiap iterasi, Greedy mengevaluasi jarak Dijkstra seluruh tujuan yang tersisa lalu memilih yang terdekat:")
            for log in hasil_greedy["log_keputusan"]:
                st.info(log)


# Jalankan animasi langkah-demi-langkah jika user menekan "Putar"
if st.session_state.animasi_aktif and hasil_aktif and hasil_aktif["ruas"]:
    max_s = len(hasil_aktif["ruas"])
    if (st.session_state.step_simulasi or 0) < max_s:
        time.sleep(0.95)
        st.session_state.step_simulasi = (st.session_state.step_simulasi or 0) + 1
        st.rerun()
    else:
        st.session_state.animasi_aktif = False
