"""Dashboard Bahari Bakar — Seafood Bakar Indonesia, Padang.
Jalankan: streamlit run app/main.py
Bahasa UI: Bahasa Indonesia. Mata uang: Rupiah.
"""
import sys
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.load import load_all
from src.metrics import compute_kpis, revenue_per_cabang, margin_per_menu, aturan_insight
from src.charts import (BRAND, line_revenue_harian, bar_menu_terlaris,
                        scatter_harga_margin, box_prep_per_stasiun, hist_prep,
                        peta_cabang, donut_kategori)

# --- Pengaturan halaman & design system ---
st.set_page_config(page_title="Bahari Bakar — Dashboard", layout="wide")
st.markdown(f"""
<style>
.stApp {{ background-color: {BRAND['neutral']}; }}
h1, h2, h3 {{ color: {BRAND['primary']}; }}
</style>""", unsafe_allow_html=True)

@st.cache_data
def muat_data():
    return load_all()

d = muat_data()
orders, items, menu = d["orders"], d["order_items"], d["menu"]
branches, inventory, tables, feedback = d["branches"], d["inventory"], d["tables"], d["feedback"]

# --- Sidebar: logo, filter global, navigasi ---
st.sidebar.image(str(ROOT / "assets" / "logo.png")) if (ROOT / "assets" / "logo.png").exists() else None
st.sidebar.title("Bahari Bakar")
st.sidebar.caption("Segar dari Laut, Nikmat Dibakar")
halaman = st.sidebar.radio("Halaman", ["Overview", "Orders", "Tables", "Kitchen",
                                       "Inventory", "Sales/Reports", "Food Cost & Profit"])

st.sidebar.header("Filter")
tgl_min, tgl_max = orders["tanggal"].min().date(), orders["tanggal"].max().date()
rentang = st.sidebar.date_input("Rentang tanggal", (tgl_min, tgl_max),
                                min_value=tgl_min, max_value=tgl_max)
cabang_pilih = st.sidebar.multiselect("Cabang", branches["branch_id"].tolist(),
                                      default=branches["branch_id"].tolist(),
                                      format_func=lambda x: branches.loc[branches["branch_id"] == x, "nama_cabang"].iloc[0])
kategori_pilih = st.sidebar.multiselect("Kategori menu", sorted(menu["kategori"].unique()),
                                        default=sorted(menu["kategori"].unique()))

# --- Terapkan filter (filter ini benar-benar memfilter KPI & grafik) ---
if len(rentang) == 2:
    t0, t1 = pd.to_datetime(rentang[0]), pd.to_datetime(rentang[1])
else:
    t0, t1 = pd.to_datetime(tgl_min), pd.to_datetime(tgl_max)
o_f = orders[(orders["tanggal"] >= t0) & (orders["tanggal"] <= t1) &
             (orders["branch_id"].isin(cabang_pilih))].copy()
menu_f = menu[menu["kategori"].isin(kategori_pilih)]
it_f = items[(items["order_id"].isin(o_f["order_id"])) &
             (items["menu_id"].isin(menu_f["menu_id"]))].copy()
fb_f = feedback[(feedback["tanggal"] >= t0) & (feedback["tanggal"] <= t1)].copy()

# KPI dihitung SATU kali dari fungsi yang sama -> konsisten di semua halaman
kpi = compute_kpis(o_f, it_f, menu, inventory, fb_f, tables)
mm = margin_per_menu(it_f, menu, o_f)
insights = aturan_insight(kpi, mm, inventory, o_f)

def kartu_kpi():
    """Tampilkan 8 KPI utama."""
    c = st.columns(4)
    c[0].metric("Total Revenue", f"Rp {kpi['total_revenue']:,.0f}")
    c[1].metric("Total Orders", f"{kpi['total_orders']}")
    c[2].metric("Rata-rata Persiapan", f"{kpi['avg_prep']:.1f} mnt")
    c[3].metric("% Tepat Waktu", f"{kpi['pct_tepat_waktu']:.1f}%")
    c = st.columns(4)
    c[0].metric("Okupansi Meja", f"{kpi['okupansi']:.1f}%")
    c[1].metric("Profit Margin", f"{kpi['profit_margin']:.1f}%")
    c[2].metric("Food Waste", f"{kpi['food_waste']:.1f}%")
    c[3].metric("Rating", f"{kpi['rating']:.2f} / 5")

def panel_insight():
    st.subheader("Insight Otomatis")
    warna = {"danger": "🔴", "warning": "🟠", "info": "🔵", "success": "🟢"}
    for ins in insights:
        st.write(f"{warna.get(ins['level'], '🔵')} **{ins['judul']}** — {ins['saran']}")

st.title(f"Bahari Bakar — {halaman}")
st.caption(f"Periode {t0.date()} s.d. {t1.date()} | {kpi['n_hari']} hari | Cabang: {len(cabang_pilih)}")

# ================= HALAMAN =================
if halaman == "Overview":
    kartu_kpi()
    panel_insight()
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(line_revenue_harian(o_f, it_f), use_container_width=True)
    with col2:
        st.plotly_chart(donut_kategori(it_f, menu), use_container_width=True)
    st.plotly_chart(peta_cabang(revenue_per_cabang(o_f, it_f, branches)), use_container_width=True)
    st.subheader("Word Cloud Ulasan Pelanggan")
    p = ROOT / "reports" / "charts" / "wordcloud_ulasan.png"
    if p.exists():
        st.image(str(p))
    st.subheader("Alur Proses Pesanan")
    p2 = ROOT / "reports" / "charts" / "alur_proses_pesanan.png"
    if p2.exists():
        st.image(str(p2))

elif halaman == "Orders":
    kartu_kpi()
    st.subheader("Daftar Pesanan (difilter)")
    tampil = o_f.merge(branches[["branch_id", "nama_cabang"]], on="branch_id", how="left")
    st.dataframe(tampil.sort_values("tanggal", ascending=False), use_container_width=True)
    st.plotly_chart(hist_prep(o_f), use_container_width=True)
    st.write(f"Pesanan terlambat (>20 mnt): **{kpi['terlambat']}** dari {kpi['total_orders']} pesanan.")

elif halaman == "Tables":
    kartu_kpi()
    st.subheader("Status Meja (36 meja, 12 per cabang)")
    # meja terpakai = pernah dipakai dine-in pada periode filter
    pakai = o_f[(o_f["channel"] == "dine-in")].drop_duplicates(["table_id"])
    tables_t = tables.copy()
    tables_t["status"] = tables_t["table_id"].apply(lambda x: "Terisi" if x in set(pakai["table_id"]) else "Kosong")
    st.dataframe(tables_t, use_container_width=True)
    st.write(f"Okupansi periode ini: **{kpi['okupansi']:.1f}%** "
             f"({pakai['table_id'].nunique()} meja berbeda terpakai).")

elif halaman == "Kitchen":
    kartu_kpi()
    st.plotly_chart(box_prep_per_stasiun(o_f, it_f, menu), use_container_width=True)
    st.plotly_chart(hist_prep(o_f), use_container_width=True)
    # rata-rata prep per stasiun
    it2 = it_f.merge(menu[["menu_id", "stasiun"]], on="menu_id")
    pertama = it2.drop_duplicates("order_id")[["order_id", "stasiun"]]
    o2 = o_f.merge(pertama, on="order_id", how="left")
    st.dataframe(o2.groupby("stasiun")["waktu_persiapan_menit"].agg(["mean", "count"]).round(1),
                 use_container_width=True)
    st.info("Stasiun Bakar dirancang paling lambat — cek insight bila rata-rata >15 menit.")

elif halaman == "Inventory":
    kartu_kpi()
    inv = inventory.copy()
    inv["status"] = inv.apply(lambda r: "Kritis" if r["stok"] <= r["stok_min"] else
                              ("Rendah" if r["stok"] <= r["stok_min"] * 1.5 else "Aman"), axis=1)
    st.dataframe(inv.sort_values("stok"), use_container_width=True)
    kritis = inv[inv["status"] == "Kritis"]
    st.write(f"Bahan kritis: **{len(kritis)}** — {', '.join(kritis['nama_bahan']) if len(kritis) else '-'}")
    naik = inv[inv["kenaikan_harga_pct"] > 15]
    st.write(f"Bahan naik harga >15%: **{', '.join(naik['nama_bahan']) if len(naik) else '-'}**")

elif halaman == "Sales/Reports":
    kartu_kpi()
    panel_insight()
    st.plotly_chart(line_revenue_harian(o_f, it_f), use_container_width=True)
    st.plotly_chart(bar_menu_terlaris(it_f, menu), use_container_width=True)
    st.plotly_chart(donut_kategori(it_f, menu), use_container_width=True)
    st.dataframe(revenue_per_cabang(o_f, it_f, branches), use_container_width=True)

else:  # Food Cost & Profit
    kartu_kpi()
    st.write(f"Total Food Cost: **Rp {kpi['food_cost']:,.0f}** | "
             f"Profit Margin: **{kpi['profit_margin']:.1f}%** | Food Waste: **{kpi['food_waste']:.1f}%**")
    st.plotly_chart(scatter_harga_margin(menu), use_container_width=True)
    tampil = mm[["nama_menu", "kategori", "harga_jual", "food_cost", "margin_pct", "qty", "revenue"]].sort_values("margin_pct")
    st.dataframe(tampil, use_container_width=True)
    st.warning("Menu bermargin <25% wajib ditindaklanjuti — lihat panel insight di Overview.")
