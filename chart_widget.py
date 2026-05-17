import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtWidgets import QWidget, QVBoxLayout


# Palet warna — konsisten di seluruh chart
PALETTE = ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4"]

THEME = {
    "bg":       "#1E293B",   # latar figure
    "ax_bg":    "#0F172A",   # latar area plot
    "text":     "#E2E8F0",   # teks & label
    "grid":     "#334155",   # garis grid
    "subtext":  "#94A3B8",   # teks sekunder
}


class SalesChartWidget(QWidget):
    """
    Widget chart Matplotlib yang bisa langsung ditambahkan ke layout PySide6.

    Cara pakai:
        self.chart = SalesChartWidget()
        layout.addWidget(self.chart)
        self.chart.plot("Bar Chart", data_dict)

    data_dict harus mengandung kunci:
        "by_product"        → DataFrame hasil summarize_by_product_line()
        "by_payment"        → DataFrame hasil summarize_by_payment()
        "by_date"           → DataFrame hasil summarize_by_date()
        "by_gender_product" → DataFrame hasil summarize_by_gender_product()
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Figure adalah area kosong tempat chart digambar
        self.figure = Figure(figsize=(7, 4), tight_layout=True)
        self.figure.patch.set_facecolor(THEME["bg"])

        # FigureCanvas adalah penghubung agar Figure bisa ditampilkan di PySide6
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background-color: transparent;")
        layout.addWidget(self.canvas)

    
    # Method utama — dipanggil setiap kali filter atau tipe chart berubah

    def plot(self, chart_type: str, data_dict: dict):
        """
        Menggambar ulang chart sesuai tipe yang dipilih user.

        WAJIB memanggil self.figure.clear() sebelum menggambar
        agar chart lama tidak menumpuk di atas chart baru.
        """
        self.figure.clear()

        if chart_type == "Bar Chart":
            self._plot_bar(data_dict.get("by_product"))

        elif chart_type == "Line Chart":
            self._plot_line(data_dict.get("by_date"))

        elif chart_type == "Pie Chart":
            self._plot_pie(data_dict.get("by_payment"))

        elif chart_type == "Grouped Bar":
            self._plot_grouped_bar(data_dict.get("by_gender_product"))

        # canvas.draw() wajib agar tampilan diperbarui di window PySide6
        self.canvas.draw()

    
    # Styling axes — diterapkan ke semua chart untuk tampilan konsisten
    
    def _style_ax(self, ax, title: str, xlabel: str = "", ylabel: str = ""):
        """Menerapkan dark theme pada satu axes."""
        ax.set_facecolor(THEME["ax_bg"])
        ax.set_title(title, color=THEME["text"], fontsize=13,
                     fontweight="bold", pad=14)
        ax.set_xlabel(xlabel, color=THEME["subtext"], fontsize=10)
        ax.set_ylabel(ylabel, color=THEME["subtext"], fontsize=10)
        ax.tick_params(colors=THEME["text"], labelsize=9)
        for spine in ax.spines.values():
            spine.set_edgecolor(THEME["grid"])
        ax.grid(axis="y", color=THEME["grid"], alpha=0.35, linewidth=0.7, zorder=0)

    
    # Bar Chart — Total Sales per Product Line
    
    def _plot_bar(self, df):
        if df is None or df.empty:
            self._show_empty()
            return

        ax = self.figure.add_subplot(111)
        self._style_ax(ax,
                       title="Total Sales per Product Line",
                       ylabel="Sales (MMK)")

        labels = df["Product line"].tolist()
        values = df["Sales"].tolist()
        x      = np.arange(len(labels))
        colors = PALETTE[:len(labels)]

        bars = ax.bar(x, values, color=colors, width=0.6,
                      edgecolor="none", zorder=3)

        # Label nilai di atas setiap bar
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(values) * 0.012,
                f"{val:,.0f}",
                ha="center", va="bottom",
                color=THEME["text"], fontsize=8, fontweight="bold",
            )

        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=18, ha="right")
        ax.set_ylim(0, max(values) * 1.18)

    
    # Line Chart — Tren Sales Harian

    def _plot_line(self, df):
        if df is None or df.empty:
            self._show_empty()
            return

        ax = self.figure.add_subplot(111)
        self._style_ax(ax,
                       title="Tren Penjualan Harian",
                       xlabel="Tanggal", ylabel="Total Sales (MMK)")

        dates  = df["Date"].dt.strftime("%d %b").tolist()
        values = df["Sales"].tolist()
        x      = np.arange(len(dates))

        # Garis utama dengan marker
        ax.plot(x, values,
                color=PALETTE[0], linewidth=2.5,
                marker="o", markersize=4,
                markerfacecolor=PALETTE[1],
                zorder=3)

        # Area di bawah garis — visual lebih informatif
        ax.fill_between(x, values, alpha=0.12, color=PALETTE[0])

        # Tampilkan max 10 label tanggal agar tidak terlalu padat
        step = max(1, len(dates) // 10)
        ax.set_xticks(x[::step])
        ax.set_xticklabels(dates[::step], rotation=35, ha="right")

    
    # Pie Chart — Distribusi Payment Method
    
    def _plot_pie(self, df):
        if df is None or df.empty:
            self._show_empty()
            return

        ax = self.figure.add_subplot(111)
        ax.set_facecolor(THEME["ax_bg"])
        ax.set_title("Distribusi Sales per Metode Pembayaran",
                     color=THEME["text"], fontsize=13,
                     fontweight="bold", pad=14)

        labels = df["Payment"].tolist()
        values = df["Sales"].tolist()
        colors = PALETTE[:len(labels)]

        wedges, texts, autotexts = ax.pie(
            values,
            labels=labels,
            colors=colors,
            autopct="%1.1f%%",
            startangle=90,
            wedgeprops={"edgecolor": THEME["bg"], "linewidth": 2.5},
            textprops={"color": THEME["text"], "fontsize": 11},
        )
        # Persentase dicetak dengan warna gelap agar terbaca di atas warna pie
        for at in autotexts:
            at.set_color("#1E293B")
            at.set_fontsize(10)
            at.set_fontweight("bold")

        ax.axis("equal")  # memastikan pie berbentuk lingkaran sempurna

    
    # Grouped Bar — Sales per Product Line dibanding per Gender
    
    def _plot_grouped_bar(self, df):
        if df is None or df.empty:
            self._show_empty()
            return

        ax = self.figure.add_subplot(111)
        self._style_ax(ax,
                       title="Sales per Product Line & Gender",
                       ylabel="Total Sales (MMK)")

        labels  = df["Product line"].tolist()
        genders = [c for c in df.columns if c != "Product line"]
        x       = np.arange(len(labels))
        width   = 0.35
        colors  = [PALETTE[0], PALETTE[1]]

        for i, gender in enumerate(genders):
            vals   = df[gender].tolist()
            offset = (i - len(genders) / 2 + 0.5) * width
            bars   = ax.bar(x + offset, vals, width,
                            label=gender,
                            color=colors[i % len(colors)],
                            edgecolor="none", zorder=3)

        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=18, ha="right")
        ax.legend(
            facecolor=THEME["bg"],
            edgecolor=THEME["grid"],
            labelcolor=THEME["text"],
            fontsize=10,
        )

    
    # Pesan ketika data kosong setelah filter
    
    def _show_empty(self):
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(THEME["ax_bg"])
        for spine in ax.spines.values():
            spine.set_edgecolor(THEME["grid"])
        ax.text(0.5, 0.5,
                "Tidak ada data untuk filter yang dipilih",
                ha="center", va="center",
                color=THEME["subtext"], fontsize=12,
                transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])
