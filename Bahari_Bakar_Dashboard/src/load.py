"""Memuat semua CSV bersih. Satu pintu masuk data untuk dashboard & laporan."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"

def load_all(clean_dir=CLEAN):
    """Kembalikan dict {nama_tabel: DataFrame}."""
    out = {}
    for name in ["branches", "menu", "tables", "inventory", "orders", "order_items", "feedback"]:
        df = pd.read_csv(clean_dir / f"{name}.csv")
        if name == "orders":
            df["tanggal"] = pd.to_datetime(df["tanggal"])
        if name == "feedback":
            df["tanggal"] = pd.to_datetime(df["tanggal"])
        if name == "inventory":
            df["tanggal_kadaluarsa"] = pd.to_datetime(df["tanggal_kadaluarsa"])
        out[name] = df
    return out

if __name__ == "__main__":
    d = load_all()
    for k, v in d.items():
        print(k, len(v), "baris | kolom:", list(v.columns))
