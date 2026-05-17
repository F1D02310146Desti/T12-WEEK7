import pandas as pd
from pathlib import Path


def load_data(csv_path: Path) -> pd.DataFrame:
    """
    Membaca CSV dan melakukan preprocessing:
    - Konversi kolom Date ke datetime
    - Tambah kolom Month dan MonthNum untuk sorting
    - Pastikan kolom numerik bertipe float
    """
    df = pd.read_csv(csv_path)

    # Konversi Date agar bisa dipakai untuk analisis tren waktu
    
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"]    = df["Date"].dt.strftime("%B")       # Nama bulan
    df["MonthNum"] = df["Date"].dt.month                # Angka bulan untuk sorting

    # memastikan kolom numerik bertipe float (antisipasi jika dibaca sebagai object)
    numeric_cols = ["Unit price", "Quantity", "Tax 5%", "Sales",
                    "cogs", "gross income", "Rating"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


# Helper untuk combobox

def get_unique_values(df: pd.DataFrame, column: str) -> list[str]:
    """Mengembalikan list nilai unik dari kolom, diawali item 'Semua'."""
    values = sorted(df[column].dropna().unique().tolist())
    return ["Semua"] + values


# Filter data sesuai pilihan user

def filter_data(df: pd.DataFrame,
                branch: str,
                customer_type: str,
                gender: str) -> pd.DataFrame:
    """
    Memfilter DataFrame berdasarkan Branch, Customer type, dan Gender.
    Nilai 'Semua' berarti kolom tersebut tidak difilter.
    """
    result = df.copy()

    if branch != "Semua":
        result = result[result["Branch"] == branch]

    if customer_type != "Semua":
        result = result[result["Customer type"] == customer_type]

    if gender != "Semua":
        result = result[result["Gender"] == gender]

    return result

# KPI — ringkasan angka untuk kartu di atas dashboard

def get_kpi(df: pd.DataFrame) -> dict:
    """
    Menghitung empat angka ringkasan utama:
    - Total Revenue (Sales)
    - Total Gross Income
    - Rata-rata Rating pelanggan
    - Jumlah transaksi
    """
    return {
        "total_revenue": df["Sales"].sum(),
        "total_gross":   df["gross income"].sum(),
        "avg_rating":    df["Rating"].mean() if len(df) > 0 else 0.0,
        "total_tx":      len(df),
    }

# Agregasi untuk tiap jenis chart

def summarize_by_product_line(df: pd.DataFrame) -> pd.DataFrame:
    """Total Sales per Product Line — Bar Chart."""
    return (
        df.groupby("Product line", sort=False)["Sales"]
        .sum()
        .reset_index()
        .sort_values("Sales", ascending=False)
    )


def summarize_by_payment(df: pd.DataFrame) -> pd.DataFrame:
    """Total Sales per metode pembayaran — Pie Chart."""
    return (
        df.groupby("Payment", sort=False)["Sales"]
        .sum()
        .reset_index()
    )


def summarize_by_date(df: pd.DataFrame) -> pd.DataFrame:
    """Total Sales per hari — Line Chart tren harian."""
    return (
        df.groupby("Date")["Sales"]
        .sum()
        .reset_index()
        .sort_values("Date")
    )


def summarize_by_gender_product(df: pd.DataFrame) -> pd.DataFrame:
    """
    Total Sales per Product Line x Gender — Grouped Bar Chart.
    Menghasilkan tabel pivot: baris = Product Line, kolom = Female / Male.
    """
    pivot = (
        df.groupby(["Product line", "Gender"])["Sales"]
        .sum()
        .unstack(fill_value=0)
        .reset_index()
    )
    return pivot


def summarize_by_branch(df: pd.DataFrame) -> pd.DataFrame:
    """Total Sales per Branch — untuk ringkasan tambahan."""
    return (
        df.groupby("Branch", sort=False)["Sales"]
        .sum()
        .reset_index()
        .sort_values("Sales", ascending=False)
    )
