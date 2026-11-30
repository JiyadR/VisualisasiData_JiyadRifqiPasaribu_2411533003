"""Satu-satunya sumber hitung KPI.
Semua halaman dashboard WAJIB memakai fungsi di sini supaya angkanya
konsisten (tidak seperti contoh Restora yang prep time-nya beda-beda).

Aturan hitung (terdokumentasi):
- Total Orders = order dengan status != 'Batal' (setelah filter tanggal/cabang).
- Revenue = sum(qty * harga_satuan) dari order_items milik order non-Batal.
- Food cost = sum(qty * food_cost menu). Profit margin = (rev-cost)/rev*100.
- Rata-rata waktu persiapan = mean waktu_persiapan_menit order non-Batal.
- % Tepat Waktu = % order dengan waktu_persiapan <= 20 menit.
- Okupansi meja = distinct (tanggal, table_id) dine-in / (36 meja x jumlah hari) *100.
- Food waste = nilai bahan yang kadaluarsa <=7 hari dari akhir periode
  / total nilai inventory *100. (Definisi ini dipakai di semua halaman.)
- Rating = mean rating feedback (setelah filter tanggal bila ada).
"""
import pandas as pd

BATAS_TERLAMBAT = 20  # menit
TARGET_MARGIN = 25    # %
TARGET_WASTE = 4.0    # %

def _aktif(orders):
    return orders[orders["status"] != "Batal"].copy()

def compute_kpis(orders, items, menu, inventory, feedback, tables):
    """Hitung 8 KPI utama dari DataFrame yang sudah difilter. Kembalikan dict."""
    o = _aktif(orders)
    n_hari = max(1, o["tanggal"].nunique()) if len(o) else 1
    # gabung items -> menu untuk food cost, hanya order aktif
    it = items[items["order_id"].isin(o["order_id"])].copy()
    m = menu.set_index("menu_id")
    it["food_cost"] = it["menu_id"].map(m["food_cost"])
    it["biaya"] = it["qty"] * it["food_cost"]
    revenue = float(it["subtotal"].sum()) if len(it) else 0.0
    food_cost = float(it["biaya"].sum()) if len(it) else 0.0
    margin = (revenue - food_cost) / revenue * 100 if revenue else 0.0
    avg_prep = float(o["waktu_persiapan_menit"].mean()) if len(o) else 0.0
    pct_tepat = float((o["waktu_persiapan_menit"] <= BATAS_TERLAMBAT).mean() * 100) if len(o) else 0.0
    # okupansi
    dine = o[(o["channel"] == "dine-in") & (o["table_id"] != "TAKEAWAY")]
    meja_terpakai = dine.drop_duplicates(["tanggal", "table_id"]).shape[0]
    total_meja = len(tables) if len(tables) else 36
    okupansi = meja_terpakai / (total_meja * n_hari) * 100 if total_meja else 0.0
    # food waste dari inventory
    inv = inventory.copy()
    inv["nilai"] = inv["stok"] * inv["harga_beli"]
    akhir = o["tanggal"].max() if len(o) else pd.Timestamp("2026-11-23")
    kadaluarsa_dekat = inv[inv["tanggal_kadaluarsa"] <= akhir + pd.Timedelta(days=7)]
    waste = float(kadaluarsa_dekat["nilai"].sum() / inv["nilai"].sum() * 100) if inv["nilai"].sum() else 0.0
    rating = float(feedback["rating"].mean()) if len(feedback) else 0.0
    return {
        "total_revenue": revenue, "total_orders": int(len(o)),
        "avg_prep": avg_prep, "pct_tepat_waktu": pct_tepat,
        "okupansi": okupansi, "profit_margin": margin,
        "food_waste": waste, "rating": rating,
        "food_cost": food_cost, "terlambat": int((o["waktu_persiapan_menit"] > BATAS_TERLAMBAT).sum()),
        "n_hari": int(n_hari),
    }

def revenue_per_cabang(orders, items, branches):
    """Revenue per cabang (untuk peta & laporan)."""
    o = _aktif(orders)
    it = items[items["order_id"].isin(o["order_id"])].copy()
    it = it.merge(o[["order_id", "branch_id"]], on="order_id", how="left")
    rev = it.groupby("branch_id")["subtotal"].sum().reset_index()
    out = branches.merge(rev, on="branch_id", how="left").fillna({"subtotal": 0})
    out = out.rename(columns={"subtotal": "revenue"})
    return out

def margin_per_menu(items, menu, orders):
    """Margin per menu dari order aktif."""
    o = _aktif(orders)
    it = items[items["order_id"].isin(o["order_id"])].copy()
    g = it.groupby("menu_id").agg(qty=("qty", "sum"), revenue=("subtotal", "sum")).reset_index()
    out = menu.merge(g, on="menu_id", how="left").fillna({"qty": 0, "revenue": 0})
    out["food_cost_total"] = out["qty"] * out["food_cost"]
    out["margin_pct_hitung"] = (out["revenue"] - out["food_cost_total"]) / out["revenue"].replace(0, pd.NA) * 100
    return out

def aturan_insight(kpis, menu_margin, inventory, orders):
    """6+ aturan insight otomatis. Kembalikan list dict {level, judul, saran}."""
    out = []
    o = _aktif(orders)
    if kpis["terlambat"] >= 5:
        out.append({"level": "danger", "judul": f"Terlambat: {kpis['terlambat']} pesanan >20 menit",
                    "saran": "Tambah juru masak di stasiun Bakar saat jam puncak 12-14 dan 18-20."})
    if kpis["avg_prep"] > 15:
        out.append({"level": "warning", "judul": f"Rata-rata persiapan {kpis['avg_prep']:.1f} menit (target ≤15)",
                    "saran": "Cek antrean stasiun Bakar; siapkan ikan dan bumbu bakar lebih awal."})
    rendah = menu_margin[menu_margin["margin_pct"] < TARGET_MARGIN]
    for _, r in rendah.iterrows():
        out.append({"level": "danger", "judul": f"Margin rendah: {r['nama_menu']} {r['margin_pct']:.1f}% (<25%)",
                    "saran": f"Naikkan harga {r['nama_menu']} atau turunkan food cost (cari pemasok lebih murah)."})
    kritis = inventory[inventory["stok"] <= inventory["stok_min"]]
    for _, r in kritis.iterrows():
        out.append({"level": "danger", "judul": f"Stok kritis: {r['nama_bahan']} tersisa {r['stok']} {r['satuan']} (min {r['stok_min']})",
                    "saran": f"Buat purchase order {r['nama_bahan']} hari ini."})
    naik = inventory[inventory["kenaikan_harga_pct"] > 15]
    for _, r in naik.iterrows():
        out.append({"level": "warning", "judul": f"Harga naik: {r['nama_bahan']} +{r['kenaikan_harga_pct']:.0f}%",
                    "saran": "Negosiasi ulang dengan pemasok atau sesuaikan harga menu berbahan ini."})
    if kpis["food_waste"] > TARGET_WASTE:
        out.append({"level": "warning", "judul": f"Food waste {kpis['food_waste']:.1f}% (target <4%)",
                    "saran": "Prioritaskan pemakaian bahan yang kadaluarsa dalam 7 hari; kurangi porsi masak berlebih."})
    # jam puncak dari data
    if len(o):
        jam_puncak = int(o["jam"].value_counts().idxmax())
        out.append({"level": "info", "judul": f"Jam puncak: pukul {jam_puncak}:00",
                    "saran": "Pastikan semua stasiun terisi penuh satu jam sebelum jam puncak."})
    if kpis["pct_tepat_waktu"] >= 90:
        out.append({"level": "success", "judul": f"Tepat waktu {kpis['pct_tepat_waktu']:.1f}% (target ≥90%)",
                    "saran": "Pertahankan; jadikan standar shift pagi dan malam."})
    return out
