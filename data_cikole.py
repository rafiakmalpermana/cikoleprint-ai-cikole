"""
Data Graf Jaringan Jalan (17 Simpul, 24 Sisi) dan Hasil Pemetaan 11 Percetakan
Asli di Kecamatan Cikole, Kota Sukabumi (Google Maps & Survei Lapangan).
"""

NODES = {
    "N1":  {"name": "Kampus UMMI (Jl. R. Syamsudin No. 50)",       "lat": -6.9182, "lon": 106.9325, "type": "start"},
    "N2":  {"name": "Simpang Jl. R. Syamsudin - Jl. Siliwangi",    "lat": -6.9195, "lon": 106.9308, "type": "junction"},
    "N3":  {"name": "Simpang Jl. R. Syamsudin - Jl. Suryakencana", "lat": -6.9171, "lon": 106.9344, "type": "junction"},
    "N4":  {"name": "Simpang Jl. A. Yani - Jl. Perintis",          "lat": -6.9219, "lon": 106.9268, "type": "junction"},
    "N5":  {"name": "Simpang Jl. R.E. Martadinata - Jl. A. Yani",  "lat": -6.9225, "lon": 106.9326, "type": "junction"},
    "N6":  {"name": "Simpang Jl. Siliwangi - Jl. R.A. Kosasih",    "lat": -6.9189, "lon": 106.9428, "type": "junction"},
    "N7":  {"name": "Photo Copy Paradise Bay",                     "lat": -6.9187, "lon": 106.9319, "type": "shop"},
    "N8":  {"name": "Wulan Fotocopy",                              "lat": -6.9176, "lon": 106.9339, "type": "shop"},
    "N9":  {"name": "NIRWANA PHOTOCOPY SUKABUMI",                  "lat": -6.9169, "lon": 106.9310, "type": "shop"},
    "N10": {"name": "Foto Copy Gledok",                            "lat": -6.9154, "lon": 106.9355, "type": "shop"},
    "N11": {"name": "Subur Foto Copy",                             "lat": -6.9218, "lon": 106.9324, "type": "shop"},
    "N12": {"name": "Prima Jaya Copier & Stationery",              "lat": -6.9215, "lon": 106.9275, "type": "shop"},
    "N13": {"name": "Sinar Fotocopy Centre",                       "lat": -6.9222, "lon": 106.9260, "type": "shop"},
    "N14": {"name": "Abadi Photo Studio & Photocopy",              "lat": -6.9231, "lon": 106.9344, "type": "shop"},
    "N15": {"name": "Photo Copy Pagaruyung",                       "lat": -6.9233, "lon": 106.9356, "type": "shop"},
    "N16": {"name": "BIAN FOTOCOPY",                               "lat": -6.9201, "lon": 106.9388, "type": "shop"},
    "N17": {"name": "FOTOKOPI CISARUA",                            "lat": -6.9184, "lon": 106.9445, "type": "shop"},
}

EDGES = [
    ("N1",  "N7",  100,  "Jl. R. Syamsudin (dua arah)"),
    ("N1",  "N8",  205,  "Jl. R. Syamsudin - Jl. Rumah Sakit Belakang (dua arah)"),
    ("N1",  "N9",  275,  "Jl. R. Syamsudin - Jl. Dewi Sartika (dua arah)"),
    ("N1",  "N11", 495,  "Jl. R. Syamsudin Selatan - Jl. R.E. Martadinata (dua arah)"),
    ("N7",  "N2",  180,  "Jl. R. Syamsudin Barat (dua arah)"),
    ("N8",  "N3",  90,   "Jl. Rumah Sakit Belakang - Jl. Suryakencana (dua arah)"),
    ("N9",  "N2",  370,  "Jl. Dewi Sartika - Jl. Siliwangi (dua arah)"),
    ("N9",  "N10", 690,  "Jl. Dewi Sartika - Jl. Suryakencana (dua arah)"),
    ("N3",  "N10", 270,  "Jl. Suryakencana (dua arah)"),
    ("N3",  "N16", 740,  "Jl. Suryakencana - Jl. Siliwangi Timur (dua arah)"),
    ("N2",  "N12", 530,  "Jl. Siliwangi - Jl. Perintis Kemerdekaan (dua arah)"),
    ("N2",  "N11", 400,  "Jl. Siliwangi - Jl. R.E. Martadinata (dua arah)"),
    ("N12", "N4",  105,  "Jl. Perintis Kemerdekaan (dua arah)"),
    ("N4",  "N13", 115,  "Jl. Ahmad Yani Barat (dua arah)"),
    ("N4",  "N5",  805,  "Jl. Ahmad Yani Tengah (dua arah)"),
    ("N11", "N5",  95,   "Jl. R.E. Martadinata (dua arah)"),
    ("N5",  "N14", 255,  "Jl. Ahmad Yani - Kebonjati (dua arah)"),
    ("N14", "N15", 160,  "Jl. Ahmad Yani Timur (dua arah)"),
    ("N15", "N16", 640,  "Jl. Kebonjati - Jl. Siliwangi (dua arah)"),
    ("N16", "N6",  565,  "Jl. Siliwangi Timur - Cisarua (dua arah)"),
    ("N6",  "N17", 235,  "Jl. R.A. Kosasih - Gg. Uben (dua arah)"),
    ("N10", "N6",  1200, "Jl. Selabatu - Jl. R.A. Kosasih (dua arah)"),
    ("N8",  "N16", 790,  "Jl. Bhayangkara - Jl. Siliwangi (dua arah)"),
    ("N7",  "N11", 440,  "Jl. Cikole - Jl. R.E. Martadinata (dua arah)"),
]


def build_graph():
    graph = {node_id: [] for node_id in NODES}
    for u, v, weight, _ in EDGES:
        graph[u].append((v, weight))
        graph[v].append((u, weight))
    return graph


def format_jam(val: float) -> str:
    """Mengubah jam desimal (misal 6.5 -> '06.30', 21.0 -> '21.00')."""
    jam = int(val)
    menit = int(round((val - jam) * 60))
    return f"{jam:02d}.{menit:02d}"


HARGA_JILID = {
    "tidak": 0,
    "lakban": 3000,
    "spiral": 8000,
    "softcover": 10000,
    "hardcover": 30000,
}

HARGA_LAMINASI = 3000
HARGA_CETAK_A3 = 5000

SHOPS = {
    "N7": {
        "nama": "Photo Copy Paradise Bay",
        "alamat": "Jl. Syamsudin. SH No.40, Cikole",
        "fc_bw": 250, "print_bw": 400, "print_warna": 1000,
        "jilid": ["lakban", "spiral", "softcover"],
        "laminasi": True, "cetak_a3": False,
        "buka": 7.0, "tutup": 21.0, "wa": True,
    },
    "N8": {
        "nama": "Wulan Fotocopy",
        "alamat": "Jl. Rumah Sakit Belakang No.11, Cikole",
        "fc_bw": 200, "print_bw": 350, "print_warna": 900,
        "jilid": ["lakban", "spiral", "softcover"],
        "laminasi": True, "cetak_a3": False,
        "buka": 6.5, "tutup": 20.5, "wa": True,
    },
    "N9": {
        "nama": "NIRWANA PHOTOCOPY SUKABUMI",
        "alamat": "Jl. Dewi Sartika, Cikole",
        "fc_bw": 200, "print_bw": 350, "print_warna": 1000,
        "jilid": ["lakban", "spiral", "softcover", "hardcover"],
        "laminasi": True, "cetak_a3": True,
        "buka": 6.5, "tutup": 21.0, "wa": True,
    },
    "N10": {
        "nama": "Foto Copy Gledok",
        "alamat": "Jl. Surya Kencana No.48, Selabatu",
        "fc_bw": 250, "print_bw": 400, "print_warna": 1000,
        "jilid": ["lakban", "spiral"],
        "laminasi": True, "cetak_a3": False,
        "buka": 7.0, "tutup": 17.0, "wa": False,
    },
    "N11": {
        "nama": "Subur Foto Copy",
        "alamat": "Jl. R.E. Martadinata No.36, Gunungparang",
        "fc_bw": 250, "print_bw": 450, "print_warna": 1000,
        "jilid": ["lakban", "spiral", "softcover", "hardcover"],
        "laminasi": True, "cetak_a3": True,
        "buka": 8.0, "tutup": 19.0, "wa": True,
    },
    "N12": {
        "nama": "Prima Jaya Copier & Stationery",
        "alamat": "Jl. Perintis Kemerdekaan No.2, Gunungparang",
        "fc_bw": 200, "print_bw": 350, "print_warna": 1000,
        "jilid": ["lakban", "spiral", "softcover", "hardcover"],
        "laminasi": True, "cetak_a3": True,
        "buka": 6.0, "tutup": 21.0, "wa": True,
    },
    "N13": {
        "nama": "Sinar Fotocopy Centre",
        "alamat": "Jl. A. Yani No.39, Gunungparang",
        "fc_bw": 250, "print_bw": 400, "print_warna": 1100,
        "jilid": ["lakban", "softcover", "hardcover"],
        "laminasi": True, "cetak_a3": True,
        "buka": 7.0, "tutup": 17.0, "wa": True,
    },
    "N14": {
        "nama": "Abadi Photo Studio & Photocopy",
        "alamat": "Jl. A. Yani No.304, Kebonjati",
        "fc_bw": 300, "print_bw": 500, "print_warna": 1200,
        "jilid": ["lakban", "spiral", "softcover"],
        "laminasi": True, "cetak_a3": True,
        "buka": 7.0, "tutup": 22.0, "wa": True,
    },
    "N15": {
        "nama": "Photo Copy Pagaruyung",
        "alamat": "Jl. A. Yani No.323, Kebonjati",
        "fc_bw": 250, "print_bw": 400, "print_warna": 1000,
        "jilid": ["lakban", "spiral", "softcover"],
        "laminasi": True, "cetak_a3": False,
        "buka": 7.0, "tutup": 19.5, "wa": True,
    },
    "N16": {
        "nama": "BIAN FOTOCOPY",
        "alamat": "Jl. Siliwangi Gg. H. Marzuki, Kebonjati",
        "fc_bw": 200, "print_bw": 350, "print_warna": 1000,
        "jilid": ["lakban", "spiral"],
        "laminasi": False, "cetak_a3": False,
        "buka": 7.0, "tutup": 20.0, "wa": False,
    },
    "N17": {
        "nama": "FOTOKOPI CISARUA",
        "alamat": "Jl. R.A. Kosasih Gg. Uben, Cisarua",
        "fc_bw": 250, "print_bw": 400, "print_warna": 1000,
        "jilid": ["lakban", "spiral", "softcover", "hardcover"],
        "laminasi": True, "cetak_a3": True,
        "buka": 8.0, "tutup": 21.0, "wa": True,
    },
}

SEARCH_SCENARIOS = [
    {"kode": "S1", "start": "N1", "goal": "N13", "ket": "Kampus UMMI -> Sinar Fotocopy Centre"},
    {"kode": "S2", "start": "N1", "goal": "N17", "ket": "Kampus UMMI -> FOTOKOPI CISARUA"},
    {"kode": "S3", "start": "N1", "goal": "N15", "ket": "Kampus UMMI -> Photo Copy Pagaruyung"},
    {"kode": "S4", "start": "N1", "goal": "N14", "ket": "Kampus UMMI -> Abadi Photo Studio & Photocopy"},
]

REASONING_CASES = [
    {
        "kode": "K1",
        "deskripsi": "Jam 14.00, Print warna 40 lbr, Softcover, Anggaran Rp50.000",
        "facts": {"jam": 14.0, "layanan": "print_warna", "lembar": 40, "jilid": "softcover", "laminasi": False, "cetak_a3": False, "anggaran": 50000, "wa": True},
        "expected_valid": ["N7", "N8", "N9", "N11", "N12", "N15", "N17"],
    },
    {
        "kode": "K2",
        "deskripsi": "Jam 21.30, Print BW 20 lbr, Lakban, Anggaran Rp20.000",
        "facts": {"jam": 21.5, "layanan": "print_bw", "lembar": 20, "jilid": "lakban", "laminasi": False, "cetak_a3": False, "anggaran": 20000, "wa": False},
        "expected_valid": ["N14"],
    },
    {
        "kode": "K3",
        "deskripsi": "Jam 10.00, Fotokopi BW 100 lbr, Tanpa jilid, Anggaran Rp22.000",
        "facts": {"jam": 10.0, "layanan": "fotokopi_bw", "lembar": 100, "jilid": "tidak", "laminasi": False, "cetak_a3": False, "anggaran": 22000, "wa": False},
        "expected_valid": ["N8", "N9", "N12", "N16"],
    },
    {
        "kode": "K4",
        "deskripsi": "Jam 11.00, Print warna 15 lbr, Hardcover + A3, Anggaran Rp60.000",
        "facts": {"jam": 11.0, "layanan": "print_warna", "lembar": 15, "jilid": "hardcover", "laminasi": False, "cetak_a3": True, "anggaran": 60000, "wa": False},
        "expected_valid": ["N9", "N11", "N12", "N13", "N17"],
    },
    {
        "kode": "K5",
        "deskripsi": "Jam 16.00, Fotokopi BW 30 lbr + Laminasi, Anggaran Rp12.000",
        "facts": {"jam": 16.0, "layanan": "fotokopi_bw", "lembar": 30, "jilid": "tidak", "laminasi": True, "cetak_a3": False, "anggaran": 12000, "wa": False},
        "expected_valid": ["N7", "N8", "N9", "N10", "N11", "N12", "N13", "N14", "N15", "N17"],
    },
    {
        "kode": "K6",
        "deskripsi": "Jam 13.00, Print warna 50 lbr + Hardcover, Anggaran Rp30.000",
        "facts": {"jam": 13.0, "layanan": "print_warna", "lembar": 50, "jilid": "hardcover", "laminasi": False, "cetak_a3": False, "anggaran": 30000, "wa": False},
        "expected_valid": [],
    },
]
