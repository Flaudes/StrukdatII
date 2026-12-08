class RouteTreeNode:
    """
    Merepresentasikan hierarki rencana perjalanan dalam bentuk General Tree:
    - Root       : Titik Awal (Start)
    - Level 1..n : Setiap Tujuan secara berjenjang, dengan persimpangan jalan
                   yang dilewati (Via) sebagai daun (leaf).
    """

    def __init__(self, label: str):
        self.label = label
        self.children: list["RouteTreeNode"] = []

    def tambah_anak(self, child: "RouteTreeNode"):
        self.children.append(child)


def bangun_route_tree(hasil_rute: dict) -> RouteTreeNode:
    """Membangun struktur General Tree dari hasil perhitungan rute."""
    if not hasil_rute["ruas"]:
        return RouteTreeNode("Titik Awal")

    root = RouteTreeNode(f"START: {hasil_rute['ruas'][0]['dari_nama']}")
    simpul_aktif = root

    for idx, ruas in enumerate(hasil_rute["ruas"], start=1):
        simpul_tujuan = RouteTreeNode(
            f"Tujuan {idx}: {ruas['ke_nama']} ({ruas['jarak_km']} km)"
        )
        simpul_aktif.tambah_anak(simpul_tujuan)

        # Persimpangan perantara menjadi cabang daun (leaf)
        for via in ruas["jalur_simpul"][1:-1]:
            simpul_tujuan.tambah_anak(RouteTreeNode(f"Via: {via}"))

        simpul_aktif = simpul_tujuan

    return root


def cetak_tree_ascii(node: RouteTreeNode, prefix: str = "", is_last: bool = True) -> str:
    """Menghasilkan visualisasi teks hierarki Tree."""
    connector = "└── " if is_last else "├── "
    lines = [prefix + connector + node.label] if prefix else [node.label]
    child_prefix = prefix + ("    " if is_last else "│   ")

    for i, child in enumerate(node.children):
        lines.append(cetak_tree_ascii(child, child_prefix, i == len(node.children) - 1))

    return "\n".join(lines)