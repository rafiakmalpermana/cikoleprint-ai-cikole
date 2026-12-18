"""
Mesin Inferensi Forward Chaining (10 Fakta & 18 Aturan Produksi IF-THEN)
untuk Menentukan Kelayakan 11 Tempat Fotokopi dan Percetakan di Kecamatan Cikole.
"""

from data_cikole import HARGA_JILID, HARGA_LAMINASI, HARGA_CETAK_A3, format_jam

RULE_DESCRIPTIONS = [
    ("R1",  "jam_buka <= F1 < jam_tutup", "F9 = buka"),
    ("R2",  "F1 < jam_buka ATAU F1 >= jam_tutup", "F9 = tutup; Kelayakan = TIDAK_LAYAK"),
    ("R3",  "F9 = buka DAN F2 = fotokopi_bw", "layanan_utama = tersedia; biaya += harga_fc * F3"),
    ("R4",  "F9 = buka DAN F2 = print_bw", "layanan_utama = tersedia; biaya += harga_pbw * F3"),
    ("R5",  "F9 = buka DAN F2 = print_warna", "layanan_utama = tersedia; biaya += harga_pwarna * F3"),
    ("R6",  "F4 = tidak", "layanan_jilid = terpenuhi"),
    ("R7",  "F4 != tidak DAN F4 tersedia di toko", "layanan_jilid = terpenuhi; biaya += tarif_jilid(F4)"),
    ("R8",  "F4 != tidak DAN F4 tidak tersedia di toko", "layanan_jilid = gagal; Kelayakan = TIDAK_LAYAK"),
    ("R9",  "F5 = ya DAN toko tidak menyediakan laminasi", "layanan_laminasi = gagal; Kelayakan = TIDAK_LAYAK"),
    ("R10", "F6 = ya DAN toko tidak menyediakan cetak A3", "layanan_a3 = gagal; Kelayakan = TIDAK_LAYAK"),
    ("R11", "F5 = ya DAN toko menyediakan laminasi", "layanan_laminasi = terpenuhi; biaya += 3000"),
    ("R12", "F6 = ya DAN toko menyediakan cetak A3", "layanan_a3 = terpenuhi; biaya += 5000"),
    ("R13", "biaya <= 0,8 * F7", "F10 = sangat_hemat"),
    ("R14", "0,8 * F7 < biaya <= F7", "F10 = sesuai"),
    ("R15", "biaya > F7", "F10 = melebihi; Kelayakan = TIDAK_LAYAK"),
    ("R16", "F8 = ya DAN toko mendukung kirim file WA", "prioritas_wa = terpenuhi (+bonus skor)"),
    ("R17", "F9 = buka DAN semua layanan terpenuhi DAN F10 = sangat_hemat", "Kelayakan = SANGAT_DIREKOMENDASIKAN"),
    ("R18", "F9 = buka DAN semua layanan terpenuhi DAN F10 = sesuai", "Kelayakan = LAYAK"),
]


def forward_chaining(shop: dict, user_facts: dict) -> dict:
    """Mengevaluasi satu tempat percetakan terhadap fakta masukan mahasiswa."""
    fired_rules = []
    inferred = set()
    biaya = 0
    bonus_wa = False

    jam = user_facts["jam"]
    layanan = user_facts["layanan"]
    lembar = user_facts["lembar"]
    jilid = user_facts["jilid"]
    laminasi = user_facts["laminasi"]
    cetak_a3 = user_facts["cetak_a3"]
    anggaran = user_facts["anggaran"]
    pref_wa = user_facts.get("wa", False)

    buka_str = format_jam(shop["buka"])
    tutup_str = format_jam(shop["tutup"])

    # Tahap 1: Jam Operasional (R1 - R2)
    if shop["buka"] <= jam < shop["tutup"]:
        inferred.add("status_buka")
        fired_rules.append(f"R1 (Buka {buka_str}-{tutup_str})")
    else:
        fired_rules.append(f"R2 (Tutup pada {format_jam(jam)} WIB)")
        return {
            "status": "TIDAK_LAYAK",
            "biaya": 0,
            "fired_rules": fired_rules,
            "bonus_wa": False,
            "alasan": f"Tutup (buka {buka_str}-{tutup_str} WIB)",
        }

    # Tahap 2: Layanan Utama & Biaya Cetak (R3 - R5)
    if layanan == "fotokopi_bw":
        biaya += shop["fc_bw"] * lembar
        inferred.add("layanan_utama_tersedia")
        fired_rules.append(f"R3 (Fotokopi BW Rp{shop['fc_bw']}/lbr)")
    elif layanan == "print_bw":
        biaya += shop["print_bw"] * lembar
        inferred.add("layanan_utama_tersedia")
        fired_rules.append(f"R4 (Print BW Rp{shop['print_bw']}/lbr)")
    elif layanan == "print_warna":
        biaya += shop["print_warna"] * lembar
        inferred.add("layanan_utama_tersedia")
        fired_rules.append(f"R5 (Print Warna Rp{shop['print_warna']}/lbr)")

    # Layanan Jilid (R6 - R8)
    if jilid == "tidak":
        inferred.add("jilid_terpenuhi")
        fired_rules.append("R6 (Tanpa Jilid)")
    elif jilid in shop["jilid"]:
        biaya += HARGA_JILID[jilid]
        inferred.add("jilid_terpenuhi")
        fired_rules.append(f"R7 (Jilid {jilid.title()} +Rp{HARGA_JILID[jilid]:,})")
    else:
        fired_rules.append(f"R8 (Tidak ada jilid {jilid})")
        return {
            "status": "TIDAK_LAYAK",
            "biaya": biaya,
            "fired_rules": fired_rules,
            "bonus_wa": False,
            "alasan": f"Tidak menyediakan jilid {jilid}",
        }

    # Layanan Laminasi (R9, R11)
    if laminasi:
        if shop["laminasi"]:
            biaya += HARGA_LAMINASI
            inferred.add("laminasi_terpenuhi")
            fired_rules.append(f"R11 (Laminasi +Rp{HARGA_LAMINASI:,})")
        else:
            fired_rules.append("R9 (Tidak ada laminasi)")
            return {
                "status": "TIDAK_LAYAK",
                "biaya": biaya,
                "fired_rules": fired_rules,
                "bonus_wa": False,
                "alasan": "Tidak menyediakan layanan laminasi",
            }

    # Layanan Cetak A3 (R10, R12)
    if cetak_a3:
        if shop["cetak_a3"]:
            biaya += HARGA_CETAK_A3
            inferred.add("a3_terpenuhi")
            fired_rules.append(f"R12 (Cetak A3 +Rp{HARGA_CETAK_A3:,})")
        else:
            fired_rules.append("R10 (Tidak ada cetak A3)")
            return {
                "status": "TIDAK_LAYAK",
                "biaya": biaya,
                "fired_rules": fired_rules,
                "bonus_wa": False,
                "alasan": "Tidak menyediakan cetak ukuran A3",
            }

    # Tahap 3: Evaluasi Anggaran (R13 - R15)
    if biaya <= 0.8 * anggaran:
        inferred.add("anggaran_sangat_hemat")
        fired_rules.append("R13 (Anggaran Sangat Hemat <=80%)")
    elif biaya <= anggaran:
        inferred.add("anggaran_sesuai")
        fired_rules.append("R14 (Anggaran Sesuai <=100%)")
    else:
        fired_rules.append(f"R15 (Biaya Rp{biaya:,} > Anggaran Rp{anggaran:,})")
        return {
            "status": "TIDAK_LAYAK",
            "biaya": biaya,
            "fired_rules": fired_rules,
            "bonus_wa": False,
            "alasan": f"Estimasi biaya (Rp{biaya:,}) melebihi anggaran",
        }

    # Preferensi Kirim File via WhatsApp (R16)
    if pref_wa and shop["wa"]:
        bonus_wa = True
        fired_rules.append("R16 (Mendukung kirim file WA)")

    # Tahap 4: Penentuan Kelayakan Akhir (R17 - R18)
    if "status_buka" in inferred and "layanan_utama_tersedia" in inferred:
        if "anggaran_sangat_hemat" in inferred:
            fired_rules.append("R17 (SANGAT_DIREKOMENDASIKAN)")
            status = "SANGAT_DIREKOMENDASIKAN"
        else:
            fired_rules.append("R18 (LAYAK)")
            status = "LAYAK"
        return {
            "status": status,
            "biaya": biaya,
            "fired_rules": fired_rules,
            "bonus_wa": bonus_wa,
            "alasan": "Memenuhi seluruh kriteria",
        }

    return {
        "status": "TIDAK_LAYAK",
        "biaya": biaya,
        "fired_rules": fired_rules,
        "bonus_wa": False,
        "alasan": "Tidak memenuhi kriteria",
    }
