# CikolePrint AI (v2) — Sistem Rekomendasi Tempat Fotokopi & Percetakan Kecamatan Cikole

Project Akhir Mata Kuliah Kecerdasan Buatan (5501029) — Kelompok **Trio Berempat** (Kelas 5B), Program Studi S1 Teknik Informatika, Universitas Muhammadiyah Sukabumi (UMMI).
Dosen Pengampu: **Asriyanik, M.T.**

## Anggota Kelompok
1. Nafhan Falah (2430511069) — Ketua
2. Rafi Akmal Permana (2430511065)
3. Moch Randra Pramudya (2430511075)
4. Muhammad Daffa Wicaksono (2430511079)

## Pembaruan Versi 2 (Sinkron dengan Laporan Revisi)
- Memuat **11 tempat fotokopi & percetakan nyata** di Kecamatan Cikole berdasarkan tautan Google Maps (Photo Copy Paradise Bay, Wulan Fotocopy, NIRWANA PHOTOCOPY SUKABUMI, Foto Copy Gledok, Subur Foto Copy, Prima Jaya Copier & Stationery, Sinar Fotocopy Centre, Abadi Photo Studio & Photocopy, Photo Copy Pagaruyung, BIAN FOTOCOPY, dan FOTOKOPI CISARUA).
- Graf jaringan jalan diperbarui menjadi **17 simpul** dan **24 sisi** berbobot meter.
- Benchmark `S1–S4` (pengurangan ekspansi A* rata-rata **45,6%**) dan verifikasi Forward Chaining `K1–K6` (**100%**).

## Cara Menjalankan (Windows PowerShell)
```powershell
cd cikoleprint-ai-v2
pip install -r requirements.txt
streamlit run app.py
```
