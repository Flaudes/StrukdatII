import html
from algoritma.graph import Graph
from algoritma.tree import RouteTreeNode

# Koordinat skematik (x, y) terkalibrasi untuk simpul utama Surabaya agar label & bobot tidak bertumpuk
_SCHEMATIC_POS: dict[str, tuple[float, float]] = {
    "TUGU": (390, 85),
    "PASAR_TURI": (265, 130),
    "BALAI_KOTA": (495, 165),
    "TP": (375, 225),
    "GUBENG": (605, 225),
    "KENJERAN": (860, 80),
    "UNAIR_C": (775, 175),
    "GALAXY": (735, 270),
    "ITS": (885, 315),
    "MERR_S": (760, 425),
    "KBS": (435, 345),
    "WONOKROMO": (445, 435),
    "ROYAL": (370, 505),
    "CITO": (540, 520),
    "PAKUWON": (195, 365),
    "CIPUTRA": (80, 355),
}

_LABEL_OFFSET: dict[str, tuple[float, float, str]] = {
    "TUGU": (0, -20, "middle"),
    "PASAR_TURI": (-16, -18, "end"),
    "BALAI_KOTA": (16, -15, "start"),
    "TP": (-16, 4, "end"),
    "GUBENG": (16, -14, "start"),
    "KENJERAN": (0, -18, "middle"),
    "UNAIR_C": (16, -14, "start"),
    "GALAXY": (-14, 22, "end"),
    "ITS": (0, 26, "middle"),
    "MERR_S": (0, 25, "middle"),
    "KBS": (-16, 4, "end"),
    "WONOKROMO": (18, 4, "start"),
    "ROYAL": (-14, 20, "end"),
    "CITO": (16, 4, "start"),
    "PAKUWON": (0, 26, "middle"),
    "CIPUTRA": (0, -20, "middle"),
}


def render_graph_svg(
    graph: Graph,
    active_paths: list[list[str]] | None = None,
    start_id: str | None = None,
    dest_order_map: dict[str, int] | None = None,
) -> str:
    """
    Menghasilkan diagram SVG interaktif untuk Weighted Graph G = (V, E)
    dengan tata letak skematik anti-tumpuk, bobot jarak jalan (km), dan sorotan rute aktif.
    """
    width, height = 980, 560
    pad_x, pad_y = 85, 65

    lats = [n["lat"] for n in graph.nodes.values()]
    lons = [n["lon"] for n in graph.nodes.values()]
    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)
    span_lat = max(max_lat - min_lat, 1e-5)
    span_lon = max(max_lon - min_lon, 1e-5)

    def proj(nid: str, lat: float, lon: float) -> tuple[float, float]:
        if nid in _SCHEMATIC_POS:
            return _SCHEMATIC_POS[nid]
        x = pad_x + ((lon - min_lon) / span_lon) * (width - 2 * pad_x)
        y = pad_y + ((max_lat - lat) / span_lat) * (height - 2 * pad_y)
        return round(x, 1), round(y, 1)

    active_pairs = set()
    if active_paths:
        for path in active_paths:
            for i in range(len(path) - 1):
                active_pairs.add(tuple(sorted((path[i], path[i + 1]))))

    pos = {nid: proj(nid, n["lat"], n["lon"]) for nid, n in graph.nodes.items()}
    dest_order_map = dest_order_map or {}

    svg_parts = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" '
        f'style="background:#fffdf7;border:2px solid #0f172a;border-radius:12px;'
        f'font-family:system-ui,-apple-system,sans-serif;">'
    ]

    # Edges + weight badges
    for u, v, bobot, _ in graph.daftar_sisi_unik():
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        is_active = tuple(sorted((u, v))) in active_pairs
        stroke = "#10b981" if is_active else "#94a3b8"
        sw = 4.5 if is_active else 2.0
        dash = "" if is_active else ' stroke-dasharray="5,4"'
        svg_parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{sw}"{dash}/>'
        )
        mx, my = round((x1 + x2) / 2, 1), round((y1 + y2) / 2, 1)
        badge_fill = "#d1fae5" if is_active else "#ffffff"
        badge_stroke = "#059669" if is_active else "#cbd5e1"
        svg_parts.append(
            f'<rect x="{mx - 19}" y="{my - 9}" width="38" height="17" rx="4" '
            f'fill="{badge_fill}" stroke="{badge_stroke}" stroke-width="1.2"/>'
            f'<text x="{mx}" y="{my + 3}" text-anchor="middle" font-size="9.5" '
            f'font-weight="700" fill="#0f172a">{bobot:.2f}</text>'
        )

    # Nodes
    for nid, n in graph.nodes.items():
        x, y = pos[nid]
        nama_singkat = (
            n["nama"]
            .replace("Surabaya", "")
            .replace("Taman Hiburan Pantai ", "Pantai ")
            .replace("Persimpangan ", "")
            .replace("Stasiun & Terminal ", "Term. ")
            .replace("Stasiun ", "St. ")
            .replace("Kampus ", "")
            .strip()
        )
        label = html.escape(nama_singkat[:24] + ("…" if len(nama_singkat) > 24 else ""))
        if nid == start_id:
            fill, stroke, r = "#facc15", "#0f172a", 14
            badge_txt = "S"
        elif nid in dest_order_map:
            fill, stroke, r = "#f472b6", "#0f172a", 13
            badge_txt = str(dest_order_map[nid])
        else:
            fill, stroke, r = "#ffffff", "#334155", 9 if n["is_landmark"] else 7
            badge_txt = ""

        svg_parts.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2.4">'
            f'<title>{html.escape(n["nama"])} ({nid})</title></circle>'
        )
        if badge_txt:
            svg_parts.append(
                f'<text x="{x}" y="{y + 4}" text-anchor="middle" font-size="11" '
                f'font-weight="800" fill="#0f172a">{badge_txt}</text>'
            )

        dx, dy, anchor = _LABEL_OFFSET.get(nid, (0, r + 15, "middle"))
        svg_parts.append(
            f'<text x="{x + dx}" y="{y + dy}" text-anchor="{anchor}" font-size="11" '
            f'font-weight="700" fill="#0f172a" '
            f'style="paint-order:stroke;stroke:#fffdf7;stroke-width:3px;">{label}</text>'
        )

    # Legend
    svg_parts.append(
        '<g transform="translate(16,14)">'
        '<rect width="380" height="30" rx="7" fill="#ffffff" fill-opacity="0.95" stroke="#0f172a" stroke-width="1.5"/>'
        '<circle cx="18" cy="15" r="6.5" fill="#facc15" stroke="#0f172a" stroke-width="1.5"/>'
        '<text x="30" y="19" font-size="11" font-weight="700" fill="#0f172a">Titik Awal</text>'
        '<circle cx="112" cy="15" r="6.5" fill="#f472b6" stroke="#0f172a" stroke-width="1.5"/>'
        '<text x="124" y="19" font-size="11" font-weight="700" fill="#0f172a">Titik Tujuan</text>'
        '<line x1="210" y1="15" x2="234" y2="15" stroke="#10b981" stroke-width="4"/>'
        '<text x="241" y="19" font-size="11" font-weight="700" fill="#0f172a">Rute Terpilih (km)</text>'
        '</g>'
    )
    svg_parts.append("</svg>")
    return "".join(svg_parts)


def _split_label_2_baris(lbl: str) -> tuple[str, str]:
    """Memecah label node Tree menjadi 2 baris agar rapi dan tidak terpotong."""
    if ":" in lbl:
        head, tail = lbl.split(":", 1)
        tail = tail.strip()
        if len(tail) > 26:
            tail = tail[:24] + "…"
        return head.strip(), tail
    return lbl[:24], ""


def render_tree_svg(root: RouteTreeNode) -> str:
    """
    Menghasilkan diagram SVG hierarki RouteTreeNode (Root = Start,
    Cabang = Tujuan per level, Daun = Persimpangan Via) dengan label 2 baris.
    """
    positions: dict[int, tuple[float, float, RouteTreeNode, int]] = {}
    edges: list[tuple[int, int]] = []
    next_x = [0]

    def _layout(node: RouteTreeNode, depth: int) -> tuple[float, int]:
        node_key = id(node)
        if not node.children:
            x = float(next_x[0])
            next_x[0] += 1
        else:
            child_xs = []
            for child in node.children:
                cx, child_key = _layout(child, depth + 1)
                edges.append((node_key, child_key))
                child_xs.append(cx)
            x = sum(child_xs) / len(child_xs)
        positions[node_key] = (x, float(depth), node, depth)
        return x, node_key

    _layout(root, 0)
    total_cols = max(next_x[0], 1)
    max_depth = max(pos[1] for pos in positions.values())

    col_w = 215
    row_h = 94
    width = max(int(total_cols * col_w + 100), 740)
    height = max(int((max_depth + 1) * row_h + 70), 280)

    def to_px(x_idx: float, depth: float) -> tuple[float, float]:
        if total_cols == 1:
            px = width / 2
        else:
            px = 115 + (x_idx / (total_cols - 1)) * (width - 230)
        py = 50 + depth * row_h
        return round(px, 1), round(py, 1)

    svg = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" '
        f'style="background:#fffdf7;border:2px solid #0f172a;border-radius:12px;'
        f'font-family:system-ui,-apple-system,sans-serif;">'
    ]

    for p_key, c_key in edges:
        px1, py1 = to_px(positions[p_key][0], positions[p_key][1])
        px2, py2 = to_px(positions[c_key][0], positions[c_key][1])
        mid_y = round((py1 + py2) / 2, 1)
        svg.append(
            f'<path d="M {px1} {py1} C {px1} {mid_y}, {px2} {mid_y}, {px2} {py2}" '
            f'fill="none" stroke="#64748b" stroke-width="2.2"/>'
        )

    for _, (x_idx, depth, node, _) in positions.items():
        px, py = to_px(x_idx, depth)
        lbl = node.label
        if lbl.startswith("START:"):
            fill, border = "#facc15", "#0f172a"
        elif lbl.startswith("Via:"):
            fill, border = "#e2e8f0", "#475569"
        else:
            fill, border = "#bbf7d0", "#059669"

        line1, line2 = _split_label_2_baris(lbl)
        box_w = max(min(max(len(line1), len(line2)) * 6.8 + 26, 210), 135)
        box_h = 46 if line2 else 34
        svg.append(
            f'<rect x="{px - box_w / 2:.1f}" y="{py - box_h / 2:.1f}" width="{box_w:.1f}" '
            f'height="{box_h}" rx="8" fill="{fill}" stroke="{border}" stroke-width="2">'
            f'<title>{html.escape(lbl)}</title></rect>'
        )
        if line2:
            svg.append(
                f'<text x="{px}" y="{py - 4}" text-anchor="middle" font-size="10" '
                f'font-weight="800" fill="#0f172a">{html.escape(line1)}</text>'
                f'<text x="{px}" y="{py + 11}" text-anchor="middle" font-size="10" '
                f'font-weight="600" fill="#1e293b">{html.escape(line2)}</text>'
            )
        else:
            svg.append(
                f'<text x="{px}" y="{py + 4}" text-anchor="middle" font-size="10.5" '
                f'font-weight="700" fill="#0f172a">{html.escape(line1)}</text>'
            )

    svg.append("</svg>")
    return "".join(svg)
