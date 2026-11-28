"""Buat PNG statis untuk laporan -> reports/charts/ (matplotlib/seaborn + wordcloud).
Jalankan: python src/make_charts.py
"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from wordcloud import WordCloud
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.load import load_all
from src.metrics import compute_kpis, revenue_per_cabang, margin_per_menu

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"
MERAH, EMAS, HIJAU = "#0B4F6C", "#E76F51", "#2A9D8F"

d = load_all()
orders, items, menu = d["orders"], d["order_items"], d["menu"]
o = orders[orders["status"] != "Batal"]

def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / name, dpi=150); plt.close(fig)
    print("saved", name)

# 1. Line revenue harian
it = items[items["order_id"].isin(o["order_id"])].merge(o[["order_id", "tanggal"]], on="order_id")
g = it.groupby("tanggal")["subtotal"].sum()
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(g.index, g.values, marker="o", color=MERAH); ax.set_title("Revenue Harian (Rp)")
ax.set_ylabel("Rp"); ax.grid(alpha=0.3); save(fig, "line_revenue_harian.png")

# 2. Bar menu terlaris
g2 = items.groupby("menu_id")["qty"].sum().reset_index().merge(menu, on="menu_id").sort_values("qty", ascending=False).head(10)
fig, ax = plt.subplots(figsize=(9, 4.5))
sns.barplot(data=g2, x="qty", y="nama_menu", ax=ax, color=MERAH)
ax.set_title("Menu Terlaris (jumlah porsi)"); save(fig, "bar_menu_terlaris.png")

# 3. Histogram waktu persiapan
fig, ax = plt.subplots(figsize=(8, 4))
sns.histplot(o["waktu_persiapan_menit"], bins=20, ax=ax, color=EMAS, kde=True)
ax.axvline(20, color=MERAH, linestyle="--", label="Batas 20 mnt"); ax.legend()
ax.set_title("Distribusi Waktu Persiapan (menit)"); save(fig, "hist_waktu_persiapan.png")

# 4. Scatter harga vs margin
fig, ax = plt.subplots(figsize=(8, 4.5))
sns.scatterplot(data=menu, x="harga_jual", y="margin_pct", s=90, color=HIJAU, ax=ax)
for _, r in menu.iterrows():
    ax.text(r["harga_jual"] + 300, r["margin_pct"] + 1, r["nama_menu"], fontsize=7)
ax.axhline(25, color=MERAH, linestyle="--", label="Target 25%"); ax.legend()
ax.set_title("Harga Jual vs Margin Menu (%)"); save(fig, "scatter_harga_margin.png")

# 5. Box plot prep per stasiun
it2 = items.merge(menu[["menu_id", "stasiun"]], on="menu_id")
pertama = it2.drop_duplicates("order_id")[["order_id", "stasiun"]]
o2 = o.merge(pertama, on="order_id", how="left")
fig, ax = plt.subplots(figsize=(8, 4.5))
sns.boxplot(data=o2, x="stasiun", y="waktu_persiapan_menit", ax=ax, hue="stasiun", palette="Set2", legend=False)
ax.set_title("Waktu Persiapan per Stasiun (menit)"); save(fig, "box_prep_stasiun.png")

# 6. Word cloud ulasan
teks = " ".join(d["feedback"]["ulasan"].astype(str))
wc = WordCloud(width=900, height=450, background_color="white", colormap="Blues").generate(teks)
fig, ax = plt.subplots(figsize=(9, 4.5)); ax.imshow(wc, interpolation="bilinear"); ax.axis("off")
ax.set_title("Word Cloud Ulasan Pelanggan"); save(fig, "wordcloud_ulasan.png")

# 7. Diagram alur proses pesanan (kualitatif ke-2)
fig, ax = plt.subplots(figsize=(10, 2.5)); ax.axis("off")
langkah = ["Pesanan\nmasuk", "Dapur\nmasak", "Pesanan\nsiap", "Antar / saji\nke meja", "Bayar &\nulasan"]
for i, s in enumerate(langkah):
    x = 0.05 + i * 0.19
    box = FancyBboxPatch((x, 0.35), 0.14, 0.3, boxstyle="round,pad=0.02",
                         facecolor=MERAH if i != 2 else HIJAU, edgecolor="white")
    ax.add_patch(box); ax.text(x + 0.07, 0.5, s, ha="center", va="center", color="white", fontsize=9, weight="bold")
    if i < 4:
        ax.annotate("", xy=(x + 0.145, 0.5), xytext=(x + 0.185, 0.5),
                    arrowprops=dict(arrowstyle="->", color=MERAH, lw=2))
ax.set_title("Alur Proses Pesanan Bahari Bakar"); save(fig, "alur_proses_pesanan.png")

# 8. Peta sederhana (statis, untuk laporan) - scatter lat/lon
rev = revenue_per_cabang(orders, items, d["branches"])
fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(rev["longitude"], rev["latitude"], s=rev["revenue"] / 3000, c=MERAH, alpha=0.7)
for _, r in rev.iterrows():
    ax.text(r["longitude"] + 0.005, r["latitude"], f"{r['nama_cabang']}\nRp {r['revenue']:,.0f}", fontsize=8)
ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude"); ax.set_title("Lokasi Cabang di Padang (ukuran = revenue)")
ax.grid(alpha=0.3); save(fig, "peta_cabang.png")
print("Selesai. KPI:", compute_kpis(orders, items, menu, d["inventory"], d["feedback"], d["tables"]))
