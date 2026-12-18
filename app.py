"""
CikolePrint AI — Sistem Rekomendasi Tempat Fotokopi dan Percetakan
bagi Mahasiswa UMMI di Kecamatan Cikole Menggunakan Forward Chaining, UCS, dan A*.
Kelompok Trio Berempat (Kelas 5B) — Universitas Muhammadiyah Sukabumi.

Jalankan dengan perintah:
    streamlit run app.py
"""

import folium
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from data_cikole import (
    EDGES,
    NODES,
    REASONING_CASES,
    SEARCH_SCENARIOS,
    SHOPS,
    build_graph,
    format_jam,
)
from inference_engine import RULE_DESCRIPTIONS, forward_chaining
from search_algorithms import astar, benchmark_search, ucs

st.set_page_config(
    page_title="CikolePrint AI | Rekomendasi Percetakan UMMI",
    page_icon="🖨️",
    layout="wide",
)

GRAPH = build_graph()

st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(90deg, #1B222A 0%, #2C3A47 100%);
        padding: 1.2rem 1.5rem;
        border-radius: 10px;
        color: #F5F2ED;
        margin-bottom: 1.2rem;
    }
    .main-header h2 { margin: 0; color: #F5F2ED; font-size: 1.55rem; }
    .main-header p { margin: 0.3rem 0 0 0; color: #D6CEC4; font-size: 0.92rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="main-header">
        <h2>CikolePrint AI — Sistem Rekomendasi Fotokopi & Percetakan Kecamatan Cikole</h2>
        <p>Trio Berempat (Kelas 5B UMMI) &bull; 11 Percetakan Cikole (17 Simpul, 24 Sisi) &bull; Forward Chaining (18 Aturan), UCS & A* (Haversine)</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def create_folium_map(highlight_path=None, valid_shops=None):
    """Membuat peta interaktif Kecamatan Cikole dengan Folium."""
    m = folium.Map(location=[-6.9195, 106.9338], zoom_start=15, tiles="CartoDB positron")

    for u, v, w, desc in EDGES:
        coords = [[NODES[u]["lat"], NODES[u]["lon"]], [NODES[v]["lat"], NODES[v]["lon"]]]
        folium.PolyLine(
            coords, color="#94A3B8", weight=2.5, opacity=0.7,
            tooltip=f"{u}-{v}: {w} m ({desc})",
        ).add_to(m)

    if highlight_path and len(highlight_path) > 1:
        route_coords = [[NODES[n]["lat"], NODES[n]["lon"]] for n in highlight_path]
        folium.PolyLine(
            route_coords, color="#DC2626", weight=5.5, opacity=0.95,
            tooltip="Rute Optimal Terpilih",
        ).add_to(m)

    for nid, info in NODES.items():
        if info["type"] == "start":
            color, icon = "red", "graduation-cap"
        elif info["type"] == "junction":
            color, icon = "gray", "circle"
        else:
            is_valid = valid_shops and nid in valid_shops
            color = "green" if is_valid else "blue"
            icon = "print"

        popup_text = f"<b>{nid} - {info['name']}</b>"
        if nid in SHOPS:
            s = SHOPS[nid]
            popup_text += (
                f"<br>{s['alamat']}"
                f"<br>FC: Rp{s['fc_bw']} | Print BW: Rp{s['print_bw']} | Warna: Rp{s['print_warna']}"
                f"<br>Buka: {format_jam(s['buka'])} - {format_jam(s['tutup'])} WIB"
            )

        folium.Marker(
            location=[info["lat"], info["lon"]],
            popup=folium.Popup(popup_text, max_width=270),
            tooltip=f"{nid}: {info['name']}",
            icon=folium.Icon(color=color, icon=icon, prefix="fa"),
        ).add_to(m)

    return m


# ==============================================================================
# SIDEBAR INPUT PARAMETER MAHASISWA
# ==============================================================================
st.sidebar.header("Parameter Kebutuhan Mahasiswa")

start_options = {
    f"{nid} - {info['name']}": nid
    for nid, info in NODES.items()
    if info["type"] != "shop"
}
start_label = st.sidebar.selectbox("Lokasi Awal", list(start_options.keys()), index=0)
start_node = start_options[start_label]

layanan_map = {
    "Fotokopi Hitam Putih": "fotokopi_bw",
    "Print Hitam Putih": "print_bw",
    "Print Warna": "print_warna",
}
layanan_label = st.sidebar.selectbox("Jenis Layanan Utama", list(layanan_map.keys()), index=2)
layanan = layanan_map[layanan_label]

lembar = st.sidebar.number_input("Jumlah Lembar", min_value=1, max_value=500, value=40, step=5)
jilid = st.sidebar.selectbox("Layanan Jilid", ["tidak", "lakban", "spiral", "softcover", "hardcover"], index=3)
laminasi = st.sidebar.checkbox("Butuh Laminasi (+Rp3.000)", value=False)
cetak_a3 = st.sidebar.checkbox("Butuh Cetak Ukuran A3 (+Rp5.000)", value=False)
pref_wa = st.sidebar.checkbox("Prioritaskan Bisa Kirim File via WhatsApp", value=True)
anggaran = st.sidebar.number_input("Anggaran Maksimal (Rp)", min_value=2000, max_value=500000, value=50000, step=5000)
jam = st.sidebar.slider("Jam Kunjungan (WIB)", min_value=0.0, max_value=23.5, value=14.0, step=0.5)

user_facts = {
    "jam": jam,
    "layanan": layanan,
    "lembar": int(lembar),
    "jilid": jilid,
    "laminasi": laminasi,
    "cetak_a3": cetak_a3,
    "anggaran": int(anggaran),
    "wa": pref_wa,
}

# ==============================================================================
# TABS UTAMA
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "1. Rekomendasi & Peta Rute",
    "2. Komparasi UCS vs A* (S1-S4)",
    "3. Pengujian Forward Chaining (K1-K6)",
    "4. Data 11 Percetakan & Graf Cikole",
])

# ------------------------------------------------------------------------------
# TAB 1: REKOMENDASI UTAMA
# ------------------------------------------------------------------------------
with tab1:
    valid_results = []
    eliminated_results = []

    for shop_id, shop_info in SHOPS.items():
        fc_res = forward_chaining(shop_info, user_facts)
        if fc_res["status"] != "TIDAK_LAYAK":
            path_u, cost_u, exp_u = ucs(GRAPH, start_node, shop_id)
            path_a, cost_a, exp_a = astar(GRAPH, NODES, start_node, shop_id)
            valid_results.append({
                "id": shop_id,
                "nama": shop_info["nama"],
                "alamat": shop_info["alamat"],
                "status": fc_res["status"],
                "biaya": fc_res["biaya"],
                "jarak": cost_a,
                "rute": " -> ".join(path_a),
                "path_list": path_a,
                "exp_ucs": exp_u,
                "exp_astar": exp_a,
                "rules": " -> ".join(fc_res["fired_rules"]),
                "bonus_wa": fc_res["bonus_wa"],
                "jam_buka": f"{format_jam(shop_info['buka'])}-{format_jam(shop_info['tutup'])}",
            })
        else:
            eliminated_results.append({
                "Kode": shop_id,
                "Nama Percetakan": shop_info["nama"],
                "Status": "TIDAK_LAYAK",
                "Alasan Eliminasi": fc_res["alasan"],
                "Aturan Pemicu": " -> ".join(fc_res["fired_rules"]),
            })

    valid_results.sort(
        key=lambda x: (
            0 if x["status"] == "SANGAT_DIREKOMENDASIKAN" else 1,
            x["biaya"],
            x["jarak"],
            0 if x["bonus_wa"] else 1,
        )
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Kandidat Valid (FC)", f"{len(valid_results)} / {len(SHOPS)} Toko")
    if valid_results:
        top = valid_results[0]
        c2.metric("Rekomendasi Terbaik #1", f"{top['id']} - {top['nama'][:18]}")
        c3.metric("Estimasi Biaya #1", f"Rp {top['biaya']:,}".replace(",", "."))
        c4.metric(
            "Jarak Optimal #1 (A*)",
            f"{top['jarak']} m",
            f"A*: {top['exp_astar']} simpul vs UCS: {top['exp_ucs']}",
        )
    else:
        c2.metric("Rekomendasi Terbaik", "Tidak Ada")
        c3.metric("Estimasi Biaya", "-")
        c4.metric("Jarak Optimal", "-")

    st.divider()

    if not valid_results:
        st.error(
            "Tidak ada tempat percetakan di Kecamatan Cikole yang memenuhi seluruh kriteria Anda "
            "(cek jam kunjungan, ketersediaan layanan, atau tingkatkan anggaran maksimal)."
        )
        st.subheader("Daftar Toko yang Dieliminasi oleh Forward Chaining")
        st.dataframe(pd.DataFrame(eliminated_results), use_container_width=True, hide_index=True)
    else:
        col_left, col_right = st.columns([1.25, 1.0])

        with col_left:
            st.subheader("Peringkat Tempat Percetakan Valid")
            df_rank = pd.DataFrame([
                {
                    "Rank": f"#{i + 1}",
                    "Kode": r["id"],
                    "Nama Percetakan": r["nama"],
                    "Status FC": r["status"],
                    "Est. Biaya (Rp)": f"Rp {r['biaya']:,}".replace(",", "."),
                    "Jarak (m)": r["jarak"],
                    "Simpul (UCS / A*)": f"{r['exp_ucs']} / {r['exp_astar']}",
                }
                for i, r in enumerate(valid_results)
            ])
            st.dataframe(df_rank, use_container_width=True, hide_index=True)

            selected_idx = st.selectbox(
                "Inspect Detail Rute & Jejak Aturan Forward Chaining:",
                range(len(valid_results)),
                format_func=lambda i: (
                    f"#{i + 1} {valid_results[i]['nama']} ({valid_results[i]['id']}) "
                    f"— Rp{valid_results[i]['biaya']:,} | {valid_results[i]['jarak']} m"
                ),
            )
            sel = valid_results[selected_idx]

            st.info(
                f"**Jalur Optimal ({start_node} → {sel['id']}):** `{sel['rute']}` (**{sel['jarak']} m**)\n\n"
                f"**Alamat & Jam Buka:** {sel['alamat']} ({sel['jam_buka']} WIB)\n\n"
                f"**Jejak Aturan Aktif:** {sel['rules']}"
            )

            with st.expander(f"Lihat {len(eliminated_results)} Toko yang Dieliminasi Forward Chaining"):
                st.dataframe(pd.DataFrame(eliminated_results), use_container_width=True, hide_index=True)

        with col_right:
            st.subheader("Visualisasi Peta & Rute Optimal Cikole")
            fmap = create_folium_map(
                highlight_path=sel["path_list"],
                valid_shops={r["id"] for r in valid_results},
            )
            components.html(fmap._repr_html_(), height=480)

# ------------------------------------------------------------------------------
# TAB 2: KOMPARASI UCS vs A* (S1 - S4)
# ------------------------------------------------------------------------------
with tab2:
    st.subheader("Benchmark Perbandingan Algoritma UCS dan A* (Skenario S1–S4)")
    st.caption(
        "Setiap skenario dijalankan 1.000 iterasi untuk mendapatkan rata-rata waktu eksekusi yang stabil "
        "(sesuai Tabel 12 Laporan Revisi)."
    )

    iterations = st.slider("Jumlah Iterasi Benchmark", 100, 2000, 1000, step=100)
    rows_bench = []
    sc_names, ucs_exps, ast_exps, ucs_times, ast_times = [], [], [], [], []

    for sc in SEARCH_SCENARIOS:
        res = benchmark_search(GRAPH, NODES, sc["start"], sc["goal"], iterations=iterations)
        u, a = res["ucs"], res["astar"]
        sc_names.append(f"{sc['kode']}\n({sc['start']}->{sc['goal']})")
        ucs_exps.append(u["expanded"])
        ast_exps.append(a["expanded"])
        ucs_times.append(u["time_ms"])
        ast_times.append(a["time_ms"])

        rows_bench.append({
            "Skenario": sc["kode"], "Algoritma": "UCS",
            "Rute": " -> ".join(u["path"]), "Path Cost (m)": u["cost"],
            "Simpul Diekspansi": u["expanded"], "Waktu (ms)": u["time_ms"],
        })
        rows_bench.append({
            "Skenario": sc["kode"], "Algoritma": "A*",
            "Rute": " -> ".join(a["path"]), "Path Cost (m)": a["cost"],
            "Simpul Diekspansi": a["expanded"], "Waktu (ms)": a["time_ms"],
        })

    avg_ucs = sum(ucs_exps) / len(ucs_exps)
    avg_ast = sum(ast_exps) / len(ast_exps)
    reduction_pct = ((avg_ucs - avg_ast) / avg_ucs) * 100.0

    m1, m2, m3 = st.columns(3)
    m1.metric("Rata-rata Simpul UCS", f"{avg_ucs:.2f} simpul")
    m2.metric("Rata-rata Simpul A*", f"{avg_ast:.2f} simpul")
    m3.metric("Pengurangan Ekspansi A*", f"{reduction_pct:.1f}%", "Lebih efisien dari UCS")

    st.dataframe(pd.DataFrame(rows_bench), use_container_width=True, hide_index=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))
    x = range(len(sc_names))
    w = 0.35

    ax1.bar([i - w / 2 for i in x], ucs_exps, w, label="UCS", color="#46505A")
    ax1.bar([i + w / 2 for i in x], ast_exps, w, label="A* (Haversine)", color="#B08D57")
    ax1.set_title("Perbandingan Jumlah Simpul Diekspansi")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(sc_names)
    ax1.set_ylabel("Simpul")
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    ax2.bar([i - w / 2 for i in x], ucs_times, w, label="UCS", color="#46505A")
    ax2.bar([i + w / 2 for i in x], ast_times, w, label="A* (Haversine)", color="#B08D57")
    ax2.set_title("Perbandingan Waktu Eksekusi Rata-rata (ms)")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(sc_names)
    ax2.set_ylabel("Waktu (ms)")
    ax2.legend()
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    st.pyplot(fig)

# ------------------------------------------------------------------------------
# TAB 3: PENGUJIAN FORWARD CHAINING (K1 - K6)
# ------------------------------------------------------------------------------
with tab3:
    st.subheader("Verifikasi Otomatis 6 Kasus Uji Reasoning (K1–K6)")
    fc_test_rows = []
    passed = 0

    for case in REASONING_CASES:
        valid_ids = []
        for sid, sinfo in SHOPS.items():
            res = forward_chaining(sinfo, case["facts"])
            if res["status"] != "TIDAK_LAYAK":
                valid_ids.append(sid)
        is_match = sorted(valid_ids) == sorted(case["expected_valid"])
        if is_match:
            passed += 1
        fc_test_rows.append({
            "Kasus": case["kode"],
            "Fakta Masukan": case["deskripsi"],
            "Toko Valid (Sistem)": ", ".join(valid_ids) if valid_ids else "0 toko (TIDAK_LAYAK)",
            "Ekspektasi": ", ".join(case["expected_valid"]) if case["expected_valid"] else "0 toko (TIDAK_LAYAK)",
            "Sesuai": "Ya" if is_match else "Tidak",
        })

    st.success(
        f"Tingkat Kesesuaian Forward Chaining: **{passed} / {len(REASONING_CASES)} "
        f"({(passed / len(REASONING_CASES)) * 100:.0f}%)**"
    )
    st.dataframe(pd.DataFrame(fc_test_rows), use_container_width=True, hide_index=True)

    st.subheader("Basis Pengetahuan (18 Aturan Produksi IF-THEN)")
    df_rules = pd.DataFrame(RULE_DESCRIPTIONS, columns=["Kode", "JIKA (Kondisi)", "MAKA (Kesimpulan / Aksi)"])
    st.dataframe(df_rules, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# TAB 4: DATA 11 PERCETAKAN & GRAF CIKOLE
# ------------------------------------------------------------------------------
with tab4:
    st.subheader("Hasil Pemetaan 11 Tempat Fotokopi & Percetakan Kecamatan Cikole")
    df_shops = pd.DataFrame([
        {
            "Kode": sid,
            "Nama Percetakan": s["nama"],
            "Alamat": s["alamat"],
            "FC BW": f"Rp{s['fc_bw']}",
            "Print BW": f"Rp{s['print_bw']}",
            "Print Warna": f"Rp{s['print_warna']}",
            "Jilid": ", ".join(s["jilid"]),
            "Laminasi": "Ya" if s["laminasi"] else "Tidak",
            "Cetak A3": "Ya" if s["cetak_a3"] else "Tidak",
            "Jam Buka": f"{format_jam(s['buka'])} - {format_jam(s['tutup'])}",
            "Kirim WA": "Ya" if s["wa"] else "Tidak",
        }
        for sid, s in SHOPS.items()
    ])
    st.dataframe(df_shops, use_container_width=True, hide_index=True)

    c_n, c_e = st.columns(2)
    with c_n:
        st.subheader("Daftar 17 Simpul Graf (Tabel 5)")
        df_nodes = pd.DataFrame([
            {"Kode": nid, "Nama Lokasi": info["name"], "Lintang": info["lat"], "Bujur": info["lon"]}
            for nid, info in NODES.items()
        ])
        st.dataframe(df_nodes, use_container_width=True, hide_index=True)
    with c_e:
        st.subheader("Daftar 24 Sisi & Bobot (Tabel 6)")
        df_edges = pd.DataFrame([
            {"No": i + 1, "Dari": u, "Ke": v, "Jarak (m)": w, "Ruas Jalan": d}
            for i, (u, v, w, d) in enumerate(EDGES)
        ])
        st.dataframe(df_edges, use_container_width=True, hide_index=True)
