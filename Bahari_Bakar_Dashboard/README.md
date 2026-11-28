# Bahari Bakar — Dashboard Analitik Seafood Bakar Indonesia

Proyek Akhir Visualisasi Data (DIF61143) — Universitas Andalas.
Brand fiktif buatan sendiri (bukan Restora): **Bahari Bakar — Seafood Bakar Indonesia, Padang**.
Tagline: *"Segar dari Laut, Nikmat Dibakar"*. Bahasa UI: Bahasa Indonesia. Mata uang: Rupiah (Rp).

## Cara menjalankan

```bash
# 1. Buat virtual environment (disarankan, supaya tidak bentrok dengan paket sistem)
python -m venv .venv
source .venv/bin/activate        # Linux/Mac
# .venv\Scripts\activate         # Windows

# 2. Install pustaka
pip install -r requirements.txt

# 3. (Sekali saja) buat dataset + grafik PNG
python src/generate_data.py
python src/make_charts.py

# 4. Jalankan dashboard
streamlit run app/main.py
# Buka http://localhost:8501 di browser
```

Catatan: di VM ini paket sistem Debian memblokir `pip install` sistem (`typing_extensions`
milik Debian tidak bisa di-uninstall). Di laptop, pakai venv seperti di atas — itu cara normalnya.
Verifikasi di VM memakai `PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages`.

## Struktur folder (mengikuti template Bab VI.2)

```
bahari-bakar-dashboard/
├── app/main.py            # Dashboard Streamlit, 7 halaman
├── src/
│   ├── generate_data.py   # Generator dataset sintetis (seed 42)
│   ├── load.py            # Memuat semua CSV bersih
│   ├── metrics.py         # SATU sumber hitung KPI + aturan insight
│   ├── charts.py          # Grafik Plotly interaktif
│   └── make_charts.py     # Grafik PNG statis untuk laporan
├── data/raw/              # CSV mentah (sengaja ada duplikat & nilai kosong)
├── data/clean/            # CSV bersih (hasil cleaning)
├── notebooks/eksplorasi.ipynb  # Eksplorasi singkat
├── assets/logo.svg, logo.png   # Logo buatan kode (bukan AI)
├── reports/charts/        # 8 PNG: line, bar, hist, scatter, box, wordcloud, alur, peta
├── requirements.txt
└── README.md
```

## Dataset sintetis (seed 42, periode 10–23 November 2026, 14 hari)

| Tabel | Baris (clean) | Isi |
|---|---:|---|
| branches | 3 | Pusat Jl. Sudirman (-0.9471, 100.3600), Bungus - Pelabuhan Bungus (-1.0450, 100.3900), Air Manis - Pantai Air Manis (-0.9850, 100.3500) |
| menu | 18 | 5 kategori, harga_jual, food_cost, margin_pct |
| tables | 36 | 12 per cabang |
| inventory | 40 | stok, stok_min, harga_beli, kenaikan_harga_pct, tanggal_kadaluarsa |
| orders | 787 | order_id, tanggal/waktu, branch_id, table_id, channel, status, waktu_persiapan_menit |
| order_items | 1.801 | order_id, menu_id, qty, harga_satuan, subtotal |
| feedback | 300 | rating 1–5, ulasan Bahasa Indonesia tentang seafood bakar |

Total orders aktif (bukan Batal): 749. Pola yang sengaja dibuat: puncak 12–14 & 18–20,
akhir pekan lebih ramai, stasiun Bakar paling lambat, **Ikan Nila Bakar margin 21,4% (<25%)**,
stok kritis Udang (8 kg < min 10) & Cumi (12 kg < min 15),
**Udang naik harga +18% (>15%)**.

### Kamus data singkat
- `orders.status`: Selesai / Batal. `orders.channel`: dine-in / takeaway / delivery.
- `orders.waktu_persiapan_menit`: menit dari pesanan masuk sampai siap; >20 menit = terlambat.
- `menu.margin_pct` = (harga_jual − food_cost) / harga_jual × 100.
- `inventory.stok_min`: batas bawah — stok ≤ stok_min = kritis.
- `order_items.subtotal` = qty × harga_satuan.

### Cleaning (raw → clean)
Data raw sengaja dikotori: 10 duplikat order, 8 `table_id` kosong, 3 waktu persiapan
outlier 120 menit, 5 duplikat item. Cleaning: hapus duplikat per `order_id`,
isi `table_id` kosong jadi `TAKEAWAY`, buang persiapan >60 menit.
Raw orders 800 → clean 787.

## KPI utama (dihitung dari data bersih, fungsi `src/metrics.py:compute_kpis`)

| KPI | Nilai (14 hari penuh, semua cabang) |
|---|---|
| Total Revenue | Rp 60.077.000 |
| Total Orders (non-Batal) | 749 |
| Rata-rata Waktu Persiapan | 14,2 menit |
| % Tepat Waktu (≤20 mnt) | 95,7% |
| Okupansi Meja | 52,8% |
| Profit Margin | 54,0% |
| Food Waste | 3,3% |
| Rating | 4,17 / 5 |
| Pesanan terlambat | 32 |

Rumus lengkap ada di docstring `src/metrics.py`. Semua halaman memakai fungsi yang sama,
jadi angka tidak akan beda-beda antar halaman.

Revenue per cabang: Pusat Rp 29.441.000, Bungus Rp 16.065.000, Air Manis Rp 14.571.000.

## Dashboard (Streamlit, 7 halaman)

Overview, Orders, Tables, Kitchen, Inventory, Sales/Reports, Food Cost & Profit.
Filter global (sidebar): rentang tanggal, cabang, kategori menu — benar-benar memfilter
KPI dan grafik. KPI: 8 (di atas). Insight otomatis: 7 aturan pada data penuh
(terlambat ≥5, margin <25%, stok kritis, harga naik >15%, waste >4%, jam puncak,
tepat waktu ≥90%).

## Visualisasi

- Kualitatif: word cloud ulasan + diagram alur proses pesanan.
- Kuantitatif: histogram waktu persiapan, scatter harga vs margin, box plot per stasiun,
  bar menu terlaris, line revenue harian.
- Geografis: peta Plotly `scatter_mapbox` (open-street-map, tanpa token) 3 cabang di Padang.
- Grafik dashboard: Plotly interaktif. PNG statis (matplotlib/seaborn) di `reports/charts/`.

## Design system (`BRAND` di `src/charts.py` & `app/main.py`)

primary biru laut dalam `#0B4F6C`, secondary oranye bara `#E76F51`, success `#2A9D8F`,
warning kuning `#E9C46A`, danger merah `#C1121F`, netral krem pasir `#FFF8E7`.

## Yang belum teruji
- Dashboard baru diuji dengan `streamlit run` singkat (timeout) di VM ini, bukan dipakai
  interaktif penuh di browser — lihat ringkasan verifikasi dari agen.
- Belum diuji di laptop TINA (Windows) — jalankan langkah di atas di venv.
