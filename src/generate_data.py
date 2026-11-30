"""Generator dataset sintetis Bahari Bakar.
Jalankan: python src/generate_data.py  (dari root proyek)
Seed 42 supaya hasilnya bisa diulang. Membuat data RAW (kotor) lalu
membersihkannya menjadi data CLEAN. Jangan ubah seed tanpa alasan.
"""
import random
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
RAW.mkdir(parents=True, exist_ok=True)
CLEAN.mkdir(parents=True, exist_ok=True)

# --- 1. Cabang (lokasi nyata di Padang) ---
branches = pd.DataFrame([
    {"branch_id": "B01", "nama_cabang": "Pusat - Jl. Sudirman", "alamat": "Jl. Sudirman No. 12, Padang",
     "latitude": -0.9471, "longitude": 100.3600, "jumlah_meja": 12},
    {"branch_id": "B02", "nama_cabang": "Bungus - Pelabuhan Bungus", "alamat": "Pelabuhan Bungus, Padang",
     "latitude": -1.0450, "longitude": 100.3900, "jumlah_meja": 12},
    {"branch_id": "B03", "nama_cabang": "Air Manis - Pantai Air Manis", "alamat": "Pantai Air Manis, Padang",
     "latitude": -0.9850, "longitude": 100.3500, "jumlah_meja": 12},
])

# --- 2. Menu (18 item). Ikan Nila Bakar sengaja bermargin rendah <25%. ---
# kolom: menu_id, nama_menu, kategori, stasiun, harga_jual, food_cost
menu_rows = [
    ("M01", "Ikan Kakap Bakar", "Ikan Bakar", "Bakar", 45000, 20000),
    ("M02", "Ikan Gurame Bakar", "Ikan Bakar", "Bakar", 55000, 25000),
    ("M03", "Ikan Nila Bakar", "Ikan Bakar", "Bakar", 28000, 22000),   # margin 21,4% -> LOW
    ("M04", "Udang Bakar Madu", "Udang & Cumi", "Bakar", 48000, 22000),
    ("M05", "Udang Saus Padang", "Udang & Cumi", "Saus", 52000, 24000),
    ("M06", "Cumi Bakar", "Udang & Cumi", "Bakar", 38000, 17000),
    ("M07", "Sotong Goreng Tepung", "Udang & Cumi", "Goreng", 32000, 14000),
    ("M08", "Kepiting Saus Padang", "Kepiting & Kerang", "Saus", 85000, 40000),
    ("M09", "Kerang Bakar", "Kepiting & Kerang", "Bakar", 30000, 13000),
    ("M10", "Lobster Bakar", "Kepiting & Kerang", "Bakar", 120000, 60000),
    ("M11", "Nasi Liwet", "Nasi & Pelengkap", "Goreng", 15000, 6000),
    ("M12", "Nasi Putih", "Nasi & Pelengkap", "Goreng", 8000, 3000),
    ("M13", "Sayur Kangkung", "Nasi & Pelengkap", "Saus", 12000, 5000),
    ("M14", "Sambal Terasi", "Nasi & Pelengkap", "Saus", 6000, 2000),
    ("M15", "Es Kelapa Muda", "Minuman & Dessert", "Minuman/Dessert", 15000, 5000),
    ("M16", "Es Teh Manis", "Minuman & Dessert", "Minuman/Dessert", 8000, 2500),
    ("M17", "Jus Alpukat", "Minuman & Dessert", "Minuman/Dessert", 18000, 7000),
    ("M18", "Es Cendol", "Minuman & Dessert", "Minuman/Dessert", 12000, 4500),
]
menu = pd.DataFrame(menu_rows, columns=["menu_id", "nama_menu", "kategori", "stasiun", "harga_jual", "food_cost"])
menu["margin_pct"] = (menu["harga_jual"] - menu["food_cost"]) / menu["harga_jual"] * 100

# --- 3. Meja (36 meja, 12 per cabang) ---
tables = []
for b in ["B01", "B02", "B03"]:
    for i in range(1, 13):
        tables.append({"table_id": f"{b}-T{i:02d}", "branch_id": b,
                       "kapasitas": [2, 4, 4, 6][i % 4],
                       "lokasi": "Teras Pantai" if i <= 6 else "Dalam Ruangan"})
tables = pd.DataFrame(tables)

# --- 4. Inventory (40 bahan) ---
bahan = [
    ("Udang", "kg", 8, 10, 95000, 18), ("Cumi", "kg", 12, 15, 75000, 6),
    ("Ikan Kakap", "kg", 25, 10, 85000, 4), ("Ikan Gurame", "kg", 20, 8, 90000, 5),
    ("Ikan Nila", "kg", 30, 12, 35000, 3), ("Kepiting", "kg", 15, 6, 150000, 7),
    ("Kerang", "kg", 18, 8, 60000, 5), ("Lobster", "kg", 6, 3, 350000, 9),
    ("Arang", "kg", 50, 20, 15000, 2), ("Bumbu Bakar", "kg", 10, 4, 45000, 3),
    ("Saus Padang", "liter", 20, 8, 35000, 4), ("Sambal Terasi", "kg", 8, 3, 30000, 2),
    ("Beras", "kg", 120, 50, 13000, 2), ("Kangkung", "ikat", 25, 10, 6000, 8),
    ("Kelapa", "butir", 30, 12, 8000, 6), ("Teh", "kg", 10, 4, 60000, 1),
    ("Gula", "kg", 50, 20, 17000, 1), ("Alpukat", "kg", 18, 8, 25000, 9),
    ("Cendol", "kg", 10, 5, 12000, 5), ("Jeruk Nipis", "kg", 6, 3, 18000, 4),
    ("Bawang Merah", "kg", 25, 10, 35000, 4), ("Bawang Putih", "kg", 20, 8, 32000, 3),
    ("Jahe", "kg", 10, 4, 28000, 2), ("Kunyit", "kg", 8, 3, 25000, 2),
    ("Serai", "kg", 12, 5, 15000, 2), ("Minyak Goreng", "liter", 40, 15, 20000, 2),
    ("Garam", "kg", 30, 10, 12000, 1), ("Tomat", "kg", 22, 10, 12000, 7),
    ("Timun", "kg", 15, 6, 9000, 5), ("Susu", "liter", 20, 8, 18000, 5),
    ("Tepung", "kg", 35, 12, 11000, 1), ("Kecap", "liter", 15, 6, 22000, 2),
    ("Margarin", "kg", 10, 4, 40000, 2), ("Daun Pisang", "ikat", 20, 8, 7000, 6),
    ("Cabai Merah", "kg", 15, 6, 55000, 8), ("Jagung", "kg", 14, 6, 12000, 5),
    ("Wortel", "kg", 18, 7, 13000, 4), ("Seledri", "kg", 5, 2, 20000, 3),
    ("Madu", "liter", 5, 2, 120000, 1), ("Es Batu", "kg", 60, 20, 5000, 1),
]
inv = pd.DataFrame(bahan, columns=["nama_bahan", "satuan", "stok", "stok_min", "harga_beli", "kenaikan_harga_pct"])
inv.insert(0, "item_id", [f"I{i:02d}" for i in range(1, 41)])
# tanggal kadaluarsa: umumnya 30-120 hari lagi, hanya 3 bahan yang
# kadaluarsa dalam 2-6 hari (supaya food waste terhitung ~4-5%, bukan 15%)
_exp_days = np.random.randint(30, 121, size=len(inv))
_exp_days[[13, 17, 27]] = [3, 5, 4]  # Kangkung, Alpukat, Tomat: cepat kadaluarsa
inv["tanggal_kadaluarsa"] = pd.to_datetime("2026-11-23") + pd.to_timedelta(_exp_days, unit="D")
# Udang sengaja naik 18% (>15%), Udang & Cumi stok kritis (di bawah stok_min)
# stok di atas sudah dibuat kritis untuk Udang (8<10) dan Cumi (12<15)

# --- 5. Orders + order_items: 10-23 Nov 2026 (14 hari) ---
tanggal = pd.date_range("2026-11-10", "2026-11-23", freq="D")
# bobot jam: puncak 12-14 dan 18-20
jam_list, jam_w = [], []
for h in range(10, 22):
    w = 3 if h in (12, 13, 18, 19) else (2 if h in (11, 14, 20) else 1)
    jam_list.append(h); jam_w.append(w)
jam_w = np.array(jam_w, dtype=float); jam_w /= jam_w.sum()

# popularitas menu (Kakap Bakar paling laris)
pop = np.array([10, 7, 6, 8, 9, 7, 5, 6, 5, 3, 7, 9, 5, 6, 7, 8, 4, 6], dtype=float)
pop /= pop.sum()

orders, items = [], []
oid = 1001
# target ~55 order/hari kerja, ~75 akhir pekan -> total >720
for d in tanggal:
    is_weekend = d.weekday() >= 5
    n_day = int(np.random.normal(72 if is_weekend else 52, 6))
    for _ in range(n_day):
        branch = np.random.choice(["B01", "B02", "B03"], p=[0.50, 0.30, 0.20])
        jam = int(np.random.choice(jam_list, p=jam_w))
        menit = int(np.random.randint(0, 60))
        channel = np.random.choice(["dine-in", "takeaway", "delivery"], p=[0.55, 0.25, 0.20])
        # meja hanya untuk dine-in
        if channel == "dine-in":
            table = f"{branch}-T{np.random.randint(1, 13):02d}"
        else:
            table = None
        status = np.random.choice(["Selesai", "Selesai", "Selesai", "Selesai", "Batal"], p=[0.24, 0.24, 0.24, 0.24, 0.04])
        # waktu persiapan: Bakar paling lambat, + per item
        n_item = int(np.random.choice([1, 2, 2, 3, 3, 4], p=[0.20, 0.25, 0.20, 0.15, 0.12, 0.08]))
        menu_pilih = np.random.choice(menu["menu_id"], size=n_item, replace=False, p=pop)
        stasiun = menu.loc[menu["menu_id"].isin(menu_pilih), "stasiun"].tolist()
        base = 9 + (4 if "Bakar" in stasiun else 0) + (1 if "Saus" in stasiun else 0)
        prep = int(round(np.random.normal(base + n_item * 1.0, 3.0)))
        prep = max(5, min(prep, 38))
        orders.append({"order_id": f"O{oid}", "tanggal": d.date(),
                       "waktu": f"{jam:02d}:{menit:02d}", "jam": jam,
                       "branch_id": branch, "table_id": table, "channel": channel,
                       "status": status, "waktu_persiapan_menit": prep,
                       "jumlah_item": n_item})
        for mid in menu_pilih:
            harga = int(menu.loc[menu["menu_id"] == mid, "harga_jual"].iloc[0])
            items.append({"order_id": f"O{oid}", "menu_id": mid,
                          "qty": int(np.random.choice([1, 1, 1, 2], p=[0.7, 0.15, 0.1, 0.05])),
                          "harga_satuan": harga})
        oid += 1

orders = pd.DataFrame(orders)
items = pd.DataFrame(items)
items["subtotal"] = items["qty"] * items["harga_satuan"]

# --- 6. Feedback (300 ulasan Bahasa Indonesia) ---
pos = ["ikan kakap bakar segar", "udang bakar madu enak", "kepiting saus padang mantap", "cumi bakar empuk",
       "es kelapa muda segar", "sambal terasi pedas pas", "pelayanan ramah", "tempat bersih dan nyaman",
       "nasi liwet gurih", "kerang bakar segar", "lobster bakar istimewa", "harga bersahabat"]
neg = ["ikan agak gosong", "udang kurang segar", "pesanan lama", "pelayanan lambat", "sambal kurang pedas",
       "meja penuh", "parkir sempit", "antrean panjang", "es kelapa kurang dingin"]
net = ["lumayan", "cukup enak", "biasa saja", "boleh dicoba", "rasa standar"]
ulasan = []
for i in range(300):
    r = np.random.choice([5, 5, 4, 4, 4, 3, 3, 2, 1], p=[0.25, 0.15, 0.2, 0.15, 0.1, 0.05, 0.05, 0.03, 0.02])
    if r >= 4:
        teks = np.random.choice(pos) + " " + np.random.choice(["sangat memuaskan", "bakal balik lagi", "recommended", "mantap"])
    elif r == 3:
        teks = np.random.choice(net) + " " + np.random.choice(["tapi pelayanan oke", "harga masih wajar"])
    else:
        teks = np.random.choice(neg) + " " + np.random.choice(["mohon diperbaiki", "kecewa sedikit"])
    ulasan.append({"feedback_id": f"F{i+1:03d}",
                   "order_id": str(np.random.choice(orders["order_id"])),
                   "rating": int(r), "ulasan": teks,
                   "tanggal": str(np.random.choice(tanggal.date.astype(str)))})
feedback = pd.DataFrame(ulasan)

# --- RAW: sisipkan data kotor untuk latihan cleaning ---
orders_raw = orders.copy()
items_raw = items.copy()
# 10 duplikat order, 8 nilai kosong di table_id dine-in, 3 prep outlier 120 menit
orders_raw = pd.concat([orders_raw, orders_raw.sample(10, random_state=1)], ignore_index=True)
idx = orders_raw.sample(8, random_state=2).index
orders_raw.loc[idx, "table_id"] = None
orders_raw.loc[orders_raw.sample(3, random_state=3).index, "waktu_persiapan_menit"] = 120
items_raw = pd.concat([items_raw, items_raw.sample(5, random_state=4)], ignore_index=True)

# simpan RAW
for name, df in [("branches", branches), ("menu", menu), ("tables", tables),
                 ("inventory", inv), ("orders", orders_raw), ("order_items", items_raw),
                 ("feedback", feedback)]:
    df.to_csv(RAW / f"{name}.csv", index=False)

# --- CLEAN: hapus duplikat, isi table_id kosong jadi 'TAKEAWAY', buang prep >60 ---
orders_c = orders_raw.drop_duplicates(subset=["order_id"], keep="first").copy()
orders_c["table_id"] = orders_c["table_id"].fillna("TAKEAWAY")
orders_c = orders_c[orders_c["waktu_persiapan_menit"] <= 60].copy()
items_c = items_raw.drop_duplicates().copy()
# order batal tidak dihitung revenue -> tandai, tapi tetap disimpan (filter di metrics)
for name, df in [("branches", branches), ("menu", menu), ("tables", tables),
                 ("inventory", inv), ("orders", orders_c), ("order_items", items_c),
                 ("feedback", feedback)]:
    df.to_csv(CLEAN / f"{name}.csv", index=False)

print(f"RAW orders: {len(orders_raw)} (duplikat+kotor), CLEAN orders: {len(orders_c)}")
print(f"order_items clean: {len(items_c)}, feedback: {len(feedback)}, menu: {len(menu)}, inventory: {len(inv)}, tables: {len(tables)}")
print(f"Rentang tanggal: {orders_c['tanggal'].min()} s.d. {orders_c['tanggal'].max()}")
print(f"Revenue kotor (semua, dari items order Selesai): cek di metrics.py")
