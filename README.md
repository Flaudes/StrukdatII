# 🗺️ GoRute Surabaya — Aplikasi Navigasi Multi-Tujuan

> **Struktur Data dan Analisa Algoritma (EC234303)**  
> Aplikasi navigasi multi-tujuan interaktif (mirip fitur *multi-stop* pada Grab/Gojek) berbasis jaringan jalan nyata **OpenStreetMap & OSRM** di Kota Surabaya. Pengguna memilih **1 titik awal** dan **beberapa titik tujuan**, lalu membandingkan rute **Sesuai Urutan** dengan rute **Otomatis (Greedy Algorithm)** lengkap dengan visualisasi **2D**, **3D**, **Graph**, **Tree**, **BFS/DFS**, dan **Step-by-Step Dijkstra**.

---

## 🎬 Simulasi Video Interaktif Aplikasi

Animasi di bawah ini direkam langsung dari aplikasi yang berjalan (`app.py`), menampilkan alur pemilihan titik awal & tujuan, perbandingan mode **Sesuai Urutan** vs **Otomatis (Greedy Algorithm)**, **Visualisasi 3D (PyDeck)**, serta inspeksi struktur data **Graph**, **Route Tree**, **BFS/DFS**, dan **Dijkstra**:

![Simulasi Interaktif GoRute Surabaya](assets/simulasi-interaktif.gif)

---

## ✨ Fitur Wajib & Kreasi Tambahan

### 1. Fitur Wajib
- **Pemilihan 1 Titik Awal & Multi-Tujuan (> 1 Tujuan)**:
  - Klik langsung pada peta OpenStreetMap (*auto-snap* otomatis ke landmark terdekat dalam radius `0.45 km`, atau membuat titik kustom baru yang otomatis terhubung ke 2 simpul jalan terdekat).
  - Atau pilih cepat melalui daftar landmark populer Surabaya di sidebar maupun tombol **`🚀 Contoh`**.
  - Mendukung pengurutan ulang (`▲` / `▼`) dan penghapusan (`✕`) titik tujuan, serta validasi agar tidak duplikat atau sama dengan titik awal.
- **Dua Cara Menjalankan Rute**:
  1. **Sesuai Urutan (*Sequential Routing*)**: Mengunjungi titik tujuan persis sesuai urutan yang dimasukkan pengguna. Jarak terpendek setiap ruas dihitung dengan algoritma **Dijkstra**.
  2. **Otomatis (*Greedy Algorithm — Nearest Neighbor*)**: Mengabaikan urutan input pengguna. Dari posisi kurir saat ini, aplikasi selalu mengevaluasi seluruh tujuan tersisa menggunakan Dijkstra dan memilih titik yang jaraknya **paling dekat lebih dulu** secara berulang hingga semua tujuan dikunjungi.
- **Informasi Lengkap untuk Kedua Mode**:
  - Garis rute berwarna per segmen pada peta interaktif.
  - Urutan kunjungan titik tujuan bernomor (`S → #1 → #2 → ...`).
  - Rincian jarak tiap ruas (km), jarak kumulatif (km), jalur persimpangan Dijkstra yang dilewati, dan **total jarak tempuh (km)**.

### 2. Kreasi Proyek
- **Visualisasi 3D Interaktif (`PyDeck`)**: Peta 3D ber-pitch miring dengan menara 3D (*ColumnLayer*) untuk Titik Awal & Titik Tujuan (tinggi menara meningkat sesuai urutan kunjungan), label `TextLayer` 3D, serta `PathLayer` 3D berwarna per ruas jalan raya.
- **Mode Bandingkan Keduanya**: Menampilkan overlay kedua rute sekaligus di peta (hijau solid = Greedy, oranye putus-putus = Sesuai Urutan), metrik penghematan (`km` & `%`), tabel ruas berdampingan, dan grafik batang perbandingan (`Altair`).
- **Simulasi Pergerakan Kurir (`▶ Putar`) & Aliran Rute (`AntPath`)**: Menjalankan simulasi kendaraan kurir secara bertahap dari Titik Awal ke setiap titik tujuan.
- **Panel Pembelajaran Struktur Data & Algoritma**:
  - **Weighted Graph & Traversal (`🕸️ Graph & BFS/DFS`)**: Diagram SVG skematik jaringan jalan Surabaya (`16` simpul, `21` ruas jalan) dengan sorotan rute aktif, verifikasi keterjangkauan (*reachability*) dengan BFS, perbandingan urutan traversal Graph BFS vs DFS, dan Adjacency List.
  - **Hierarki Route Tree (`🌳 Route Tree`)**: Diagram pohon SVG & ASCII (`Root = Start`, `Cabang = Tujuan`, `Daun = Persimpangan Via`) beserta traversal Tree BFS (*Level-Order*) dan Tree DFS (*Pre-Order*).
  - **Inspeksi Dijkstra & Log Greedy (`⚡ Dijkstra & Greedy Log`)**: Tabel langkah demi langkah Min-Heap Priority Queue & relaksasi sisi Dijkstra untuk tiap ruas, serta log evaluasi kandidat Nearest Neighbor di setiap iterasi Greedy.

---

## 📊 Contoh Hasil Perbandingan (Studi Kasus Surabaya)

Pada skenario bawaan (**`🚀 Contoh`**), pengguna memasukkan urutan kunjungan zig-zag lintas Surabaya Timur–Barat–Utara–Tengah:
- **Titik Awal (`S`)**: Kampus ITS Sukolilo
- **Urutan Input Tujuan**: `1. Pakuwon Mall Surabaya Barat` → `2. Galaxy Mall Surabaya` → `3. Stasiun Pasar Turi` → `4. Stasiun Surabaya Gubeng`

| Aspek | Mode Sesuai Urutan | Mode Otomatis (Greedy Algorithm) |
| :--- | :--- | :--- |
| **Urutan Kunjungan** | ITS → Pakuwon Mall → Galaxy Mall → Pasar Turi → Gubeng | ITS → Galaxy Mall → Gubeng → Pasar Turi → Pakuwon Mall |
| **Jarak Ruas 1** | `21.212 km` (ITS → Pakuwon Mall) | `2.577 km` (ITS → Galaxy Mall) |
| **Jarak Ruas 2** | `18.635 km` (Pakuwon Mall → Galaxy Mall) | `5.127 km` (Galaxy Mall → Gubeng) |
| **Jarak Ruas 3** | `11.398 km` (Galaxy Mall → Pasar Turi) | `6.271 km` (Gubeng → Pasar Turi) |
| **Jarak Ruas 4** | `6.271 km` (Pasar Turi → Gubeng) | `14.272 km` (Pasar Turi → Pakuwon Mall) |
| **Total Jarak Tempuh** | **`57.516 km`** | **`28.247 km`** |
| **Efisiensi Greedy** | — | **Hemat `29.269 km` (`50.9%` lebih pendek)** |

### Galeri Tampilan Aplikasi

| Mode Sesuai Urutan (2D) | Mode Otomatis Greedy (2D) |
| :---: | :---: |
| ![Mode Sesuai Urutan](assets/simulasi-2d-urutan.png) | ![Mode Otomatis Greedy](assets/simulasi-2d-greedy.png) |

| Mode Bandingkan Overlay (2D) | Visualisasi 3D (PyDeck) |
| :---: | :---: |
| ![Bandingkan Rute](assets/simulasi-bandingkan.png) | ![Visualisasi 3D](assets/visualisasi-3d.png) |

| Weighted Graph SVG & BFS/DFS | Hierarki Route Tree SVG |
| :---: | :---: |
| ![Weighted Graph](assets/graph-struktur.png) | ![Route Tree](assets/route-tree.png) |

| Grafik Perbandingan Ruas | Step-by-Step Dijkstra & Log Greedy |
| :---: | :---: |
| ![Grafik Perbandingan](assets/grafik-perbandingan.png) | ![Dijkstra & Greedy Log](assets/dijkstra-greedy-log.png) |

---

## 🏗️ Arsitektur & Penjelasan Kode

### Alur Kerja Sistem

```mermaid
flowchart TD
    U["Pengguna (Klik Peta / Preset / Contoh)"] --> G["Graph Jaringan Jalan Surabaya (algoritma/graph.py)"]
    OSM["OpenStreetMap & OSRM + Cache Lokal (data/osrm_cache.json)"] --> G
    G --> M1["Mode 1: Sesuai Urutan (algoritma/greedy.py)"]
    G --> M2["Mode 2: Otomatis Greedy (algoritma/greedy.py)"]
    M1 --> DJ["Shortest Path Dijkstra + Jejak (algoritma/dijkstra.py)"]
    M2 --> DJ
    DJ --> UI1["Peta 2D Folium + AntPath & Peta 3D PyDeck (app.py)"]
    DJ --> UI2["Route Tree & Traversal BFS/DFS (tree.py, bfs.py, dfs.py)"]
    DJ --> UI3["Diagram SVG Graph & Tree (algoritma/visualizer.py)"]
```

### Stack Teknologi
- **Bahasa**: Python 3.14
- **Antarmuka Web**: `streamlit`
- **Peta 2D & Animasi Rute**: `folium` (`AntPath` plugin), `streamlit-folium`, *tile* OpenStreetMap
- **Visualisasi 3D**: `pydeck` (`ColumnLayer`, `PathLayer`, `ScatterplotLayer`, `TextLayer`)
- **Grafik Perbandingan**: `altair` & `pandas`
- **Data Jarak & Geometri Jalan Nyata**: OSRM Public Driving API (`router.project-osrm.org`) dengan cache lokal `data/osrm_cache.json` serta *fallback* rumus Haversine (`× 1.25`) jika *offline*

### Struktur File & Penjelasan Tiap Modul

| File | Peran & Penjelasan Kode |
| :--- | :--- |
| [`app.py`](app.py) | Antarmuka utama Streamlit: inisialisasi 16 simpul & 21 ruas jalan Surabaya, manajemen *session state* titik awal & daftar tujuan, peta 2D Folium + *click-to-snap*, visualisasi 3D PyDeck, animasi pergerakan kurir (`▶ Putar`), serta 5 tab analitik. |
| [`algoritma/graph.py`](algoritma/graph.py) | Implementasi kelas `Graph` berbobot (*Weighted Graph* $G = (V, E)$) menggunakan *Adjacency List* (`self.nodes` dan `self.adj`). Mendukung `tambah_banyak_sisi()` secara paralel, `cari_simpul_terdekat()` untuk snapping klik peta, dan `hubungkan_titik_kustom()` untuk menyambungkan titik koordinat bebas ke $k$ simpul terdekat. |
| [`algoritma/dijkstra.py`](algoritma/dijkstra.py) | Implementasi algoritma **Dijkstra** menggunakan Min-Heap Priority Queue (`heapq`). Fungsi `dijkstra_dengan_jejak()` menghitung jarak jalan terpendek antar dua simpul sekaligus merekam riwayat ekspansi & relaksasi sisi per langkah untuk ditampilkan pada tab inspeksi. |
| [`algoritma/greedy.py`](algoritma/greedy.py) | Implementasi dua logika routing wajib: `rute_sesuai_urutan()` (mengikuti urutan daftar tujuan pengguna) dan `rute_greedy()` (*Nearest Neighbor*: pada setiap iterasi memilih tujuan tersisa dengan jarak Dijkstra paling kecil dan mencatat `log_keputusan`). |
| [`algoritma/tree.py`](algoritma/tree.py) | Membangun struktur *General Tree* (`RouteTreeNode`) dari hasil rute melalui `bangun_route_tree()`: *Root* adalah titik awal, cabang berjenjang adalah tiap titik tujuan, dan daun adalah simpul persimpangan perantara (`Via`). |
| [`algoritma/bfs.py`](algoritma/bfs.py) | Implementasi **Breadth-First Search (BFS)** menggunakan `collections.deque` (FIFO Queue) pada Graph (`bfs_graph` untuk cek *reachability* dan jarak hop) dan pada Route Tree (`bfs_tree` untuk *Level-Order Traversal*). |
| [`algoritma/dfs.py`](algoritma/dfs.py) | Implementasi **Depth-First Search (DFS)** secara rekursif pada Graph (`dfs_graph`) dan pada Route Tree (`dfs_tree` untuk *Pre-Order Traversal*). |
| [`algoritma/utils.py`](algoritma/utils.py) | Menghitung jarak Haversine (`haversine_km`), mengambil rute jalan raya nyata dari OSRM (`ambil_rute_jalan_osm`), dan mengelola cache memori serta disk (`data/osrm_cache.json`) agar startup instan dan tetap berjalan saat *offline*. |
| [`algoritma/visualizer.py`](algoritma/visualizer.py) | Generator diagram SVG murni (tanpa dependensi eksternal) untuk menampilkan *Weighted Graph* skematik (`render_graph_svg`) dan hierarki *Route Tree* (`render_tree_svg`). |
| [`tests/test_algoritma.py`](tests/test_algoritma.py) | Pengujian unit otomatis untuk Dijkstra (termasuk *edge case* `start == goal`), perbandingan rute zig-zag Sesuai Urutan vs Greedy, deduplikasi input, BFS/DFS, Tree, dan generator SVG. |

### Kompleksitas Algoritma
Misalkan $V$ jumlah simpul, $E$ jumlah ruas jalan, dan $k$ jumlah titik tujuan:
- **Dijkstra (Min-Heap)**: $O((V + E) \log V)$ untuk satu pencarian rute terpendek antar dua titik.
- **Mode Sesuai Urutan**: Menjalankan Dijkstra sebanyak $k$ kali → $O(k \cdot (V + E) \log V)$.
- **Mode Otomatis (Greedy Nearest Neighbor)**: Pada iterasi ke-$i$ mengevaluasi $(k - i + 1)$ kandidat tujuan → total $\frac{k(k+1)}{2}$ pemanggilan Dijkstra → $O(k^2 \cdot (V + E) \log V)$.
- **BFS & DFS Graph**: $O(V + E)$.

> **Catatan Algoritmik (EAS)**: Algoritma Greedy *Nearest Neighbor* selalu memilih langkah terbaik secara lokal (*locally optimal*). Pada kasus navigasi multi-tujuan, pendekatan ini sangat cepat ($O(k^2 (V+E)\log V)$ dibanding $O(k!)$ *brute-force* TSP) dan sering menghasilkan penghematan jarak besar pada urutan acak/zig-zag, meskipun secara matematis tidak selalu menjamin optimum global untuk seluruh konfigurasi graf (*Traveling Salesman Problem*).

---

## 🚀 Cara Menjalankan Aplikasi

### 1. Clone Repository
```bash
git clone https://github.com/Flaudes/StrukdatII.git
cd StrukdatII
```

### 2. Buat Virtual Environment & Instal Dependensi
Menggunakan `uv` (disarankan) atau `pip`:
```bash
# Menggunakan uv
uv venv .venv
uv pip install -r req.txt

# Atau menggunakan python venv & pip standar
python -m venv .venv
.venv\Scripts\activate
pip install -r req.txt
```

### 3. Jalankan Aplikasi Web
```bash
.venv\Scripts\streamlit.exe run app.py
```
Buka browser pada alamat yang muncul (default: `http://localhost:8501`).

### 4. Jalankan Pengujian Unit Algoritma
```bash
.venv\Scripts\python.exe tests\test_algoritma.py
```
