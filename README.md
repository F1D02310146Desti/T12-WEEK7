# T7-week12 — Dashboard Visualisasi Data PySide6

> **Nama   :** Muh.Rizky Destiawansyah
> **NIM    :** F1D02310146
> **Kelas  :** D
> **Tugas  :** Praktikum PySide6 — Materi 6 Visualisasi Data  

---

## Dataset

**Supermarket Sales Analysis — Kaggle**  
🔗 https://www.kaggle.com/datasets/faresashraf1001/supermarket-sales

Dataset ini berisi **1.000 transaksi penjualan** dari tiga cabang supermarket selama periode Januari–Maret 2019.

### Kolom Utama

| Kolom | Tipe | Keterangan |
|---|---|---|
| `Invoice ID` | String | ID unik setiap transaksi |
| `Branch` | Kategori | Cabang toko: Alex, Giza, Cairo |
| `City` | String | Kota lokasi cabang (Yangon, Naypyitaw, Mandalay) |
| `Customer type` | Kategori | Jenis pelanggan: Member / Normal |
| `Gender` | Kategori | Jenis kelamin: Female / Male |
| `Product line` | Kategori | 6 kategori produk (Health & Beauty, Electronics, dll.) |
| `Unit price` | Float | Harga satuan produk |
| `Quantity` | Integer | Jumlah unit yang dibeli |
| `Tax 5%` | Float | Pajak 5% dari subtotal |
| `Sales` | Float | Total pembayaran (termasuk pajak) |
| `Date` | Date | Tanggal transaksi |
| `Time` | Time | Jam transaksi |
| `Payment` | Kategori | Metode pembayaran: Ewallet / Cash / Credit card |
| `cogs` | Float | Cost of goods sold |
| `gross margin percentage` | Float | Persentase margin kotor (konstan 4.76%) |
| `gross income` | Float | Pendapatan kotor |
| `Rating` | Float | Penilaian kepuasan pelanggan (skala 1–10) |

---

## Struktur Project

```
T7-week12/
├── main.py               ← Entry point — titik awal menjalankan aplikasi
├── dashboard_window.py   ← UI layer — menyusun tampilan dashboard
├── chart_widget.py       ← Chart layer — widget Matplotlib
├── data_loader.py        ← Data layer — baca CSV, filter, agregasi Pandas
├── data/
│   └── SuperMarket_Analysis.csv  ← Dataset dari Kaggle (1000 baris)
└── README.md
```

---

## Fitur Aplikasi

| Fitur | Detail |
|---|---|
| ✅ Data ≥ 50 baris (Kaggle CSV) | 1.000 transaksi nyata |
| ✅ QTableWidget data mentah | 12 kolom penting, Rating ≥ 8 berwarna kuning |
| ✅ Minimal 2 jenis chart | **4 chart**: Bar, Line, Pie, Grouped Bar |
| ✅ Filter kategori | Branch · Customer Type · Gender |
| ✅ Pilihan tipe chart | ComboBox 4 opsi |
| ✅ Tombol Refresh | Memperbarui semua komponen |
| ✅ Tombol Export Chart ke PNG | Dialog simpan + nama file otomatis |
| ✅ KPI Cards | Total Revenue · Gross Income · Avg Rating · Jumlah Transaksi |
| ✅ Dataset Kaggle dijelaskan | Terpenuhi (bonus nilai) |

### Jenis Chart

| Chart | Sumbu X / Kategori | Sumbu Y / Nilai |
|---|---|---|
| **Bar Chart** | Product Line (6 kategori) | Total Sales |
| **Line Chart** | Tanggal harian | Total Sales per hari |
| **Pie Chart** | Payment Method | Persentase Sales |
| **Grouped Bar** | Product Line | Sales per Gender (Female vs Male) |

---

## Cara Menjalankan

### 1. Buat virtual environment

```bash
python -m venv .venv
```

### 2. Aktifkan environment

```bash
# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3. Install dependency

```bash
pip install PySide6 matplotlib pandas numpy
```

### 4. Jalankan

```bash
python main.py
```

---

## Screenshot

> *(Ambil screenshot setelah aplikasi berjalan, lalu letakkan di sini)*

### Tampilan Utama — Bar Chart
![Bar Chart](screenshots/bar_chart.png)

### Tren Harian — Line Chart
![Line Chart](screenshots/line_chart.png)

### Distribusi Pembayaran — Pie Chart
![Pie Chart](screenshots/pie_chart.png)

### Perbandingan Gender — Grouped Bar
![Grouped Bar](screenshots/grouped_bar.png)

---

## Penjelasan Desain

Aplikasi menggunakan **dark theme** dengan aksen biru (#3B82F6) untuk tampilan profesional layaknya dashboard bisnis nyata.

Arsitektur mengikuti prinsip **Separation of Concerns (SoC)**:
- `data_loader.py` — hanya urusan baca, filter, dan agregasi data
- `chart_widget.py` — hanya urusan menggambar grafik
- `dashboard_window.py` — hanya urusan menyusun tampilan UI
- `main.py` — hanya titik masuk program

Pembaruan dashboard mengikuti urutan yang aman: **filter → KPI → chart → tabel → status**, sehingga semua komponen selalu sinkron dengan filter aktif.

---

## Rubrik

| Komponen | Bobot | Implementasi |
|---|---|---|
| Integrasi Matplotlib di PySide6 | 25% | `FigureCanvasQTAgg` di `chart_widget.py`, 4 jenis chart |
| Pengolahan data dengan Pandas | 20% | Groupby, filter, agregasi di `data_loader.py` |
| Filter dan update chart interaktif | 20% | 3 filter + 1 pemilih chart, semua terhubung ke `_refresh_all()` |
| Tabel, ringkasan, dan layout dashboard | 20% | 4 KPI cards + QTableWidget + QSplitter |
| Struktur project dan dokumentasi | 15% | 4 file terpisah (SoC) + README lengkap |
| **Bonus**: dataset Kaggle dijelaskan | Bonus | ✅ Tabel kolom lengkap di README |
