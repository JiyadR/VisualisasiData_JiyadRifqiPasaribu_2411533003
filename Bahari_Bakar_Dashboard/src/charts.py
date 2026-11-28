"""Grafik Plotly (interaktif, untuk dashboard) + fungsi simpan PNG statis.
Semua grafik utama dashboard memakai Plotly. PNG di reports/charts/
dibuat oleh src/make_charts.py memakai matplotlib/seaborn.
"""
import plotly.express as px
import plotly.graph_objects as go

BRAND = {
    "primary": "#0B4F6C", "secondary": "#E76F51", "success": "#2A9D8F",
    "warning": "#E9C46A", "danger": "#C1121F", "neutral": "#FFF8E7",
}
PALETTE = ["#0B4F6C", "#E76F51", "#2A9D8F", "#E9C46A", "#118AB2", "#073B4C"]

def line_revenue_harian(orders, items):
    o = orders[orders["status"] != "Batal"]
    it = items[items["order_id"].isin(o["order_id"])].merge(
        o[["order_id", "tanggal"]], on="order_id")
    g = it.groupby("tanggal")["subtotal"].sum().reset_index()
    fig = px.line(g, x="tanggal", y="subtotal", markers=True,
                  title="Revenue Harian (Rp)", color_discrete_sequence=[BRAND["primary"]])
    fig.update_layout(yaxis_title="Revenue (Rp)")
    return fig

def bar_menu_terlaris(items, menu, top=10):
    g = items.groupby("menu_id")["qty"].sum().reset_index().merge(menu, on="menu_id")
    g = g.sort_values("qty", ascending=False).head(top)
    fig = px.bar(g, x="qty", y="nama_menu", orientation="h",
                 title="Menu Terlaris (jumlah porsi)", color_discrete_sequence=[BRAND["primary"]])
    fig.update_layout(yaxis=dict(autorange="reversed"))
    return fig

def scatter_harga_margin(menu):
    fig = px.scatter(menu, x="harga_jual", y="margin_pct", text="nama_menu",
                     title="Harga Jual vs Margin Menu (%)",
                     color_discrete_sequence=[BRAND["success"]])
    fig.add_hline(y=25, line_dash="dash", annotation_text="Target margin 25%")
    fig.update_traces(textposition="top center")
    return fig

def box_prep_per_stasiun(orders, items, menu):
    o = orders[orders["status"] != "Batal"].copy()
    # stasiun dominan per order: stasiun dari item pertama
    it = items.merge(menu[["menu_id", "stasiun"]], on="menu_id")
    pertama = it.drop_duplicates("order_id")[["order_id", "stasiun"]]
    o = o.merge(pertama, on="order_id", how="left")
    fig = px.box(o, x="stasiun", y="waktu_persiapan_menit",
                 title="Waktu Persiapan per Stasiun (menit)",
                 color="stasiun", color_discrete_sequence=PALETTE)
    return fig

def hist_prep(orders):
    o = orders[orders["status"] != "Batal"]
    fig = px.histogram(o, x="waktu_persiapan_menit", nbins=20,
                       title="Distribusi Waktu Persiapan (menit)",
                       color_discrete_sequence=[BRAND["secondary"]])
    fig.add_vline(x=20, line_dash="dash", annotation_text="Batas terlambat 20 mnt")
    return fig

def peta_cabang(rev_cabang):
    fig = px.scatter_mapbox(rev_cabang, lat="latitude", lon="longitude",
                            size="revenue", color="nama_cabang", hover_name="nama_cabang",
                            hover_data={"revenue": ":,.0f", "latitude": False, "longitude": False},
                            zoom=11, height=450, title="Peta Cabang di Padang (ukuran = revenue)")
    fig.update_layout(mapbox_style="open-street-map")
    return fig

def donut_kategori(items, menu):
    g = items.merge(menu[["menu_id", "kategori"]], on="menu_id")
    g = g.groupby("kategori")["subtotal"].sum().reset_index()
    fig = px.pie(g, values="subtotal", names="kategori", hole=0.4,
                 title="Revenue per Kategori", color_discrete_sequence=PALETTE)
    return fig
