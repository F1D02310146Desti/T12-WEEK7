from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem,
    QFileDialog, QFrame, QSizePolicy,
    QHeaderView, QSplitter, QGroupBox,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont

from chart_widget import SalesChartWidget
from data_loader import (
    load_data, get_unique_values, filter_data, get_kpi,
    summarize_by_product_line, summarize_by_payment,
    summarize_by_date, summarize_by_gender_product,
)

PAGE_SIZE = 1000

STYLESHEET = """
QMainWindow, QWidget {
    background-color: #F5F5F5;
    color: #222222;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
}

QGroupBox {
    border: 1px solid #CCCCCC;
    border-radius: 4px;
    margin-top: 6px;
    padding-top: 6px;
    background-color: #FFFFFF;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 8px;
    color: #555555;
    font-size: 11px;
}

QLabel {
    color: #333333;
}

QComboBox {
    background-color: #FFFFFF;
    color: #222222;
    border: 1px solid #BBBBBB;
    border-radius: 3px;
    padding: 4px 8px;
    min-width: 110px;
}
QComboBox:focus {
    border: 1px solid #888888;
}
QComboBox::drop-down { border: none; width: 18px; }
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #222222;
    selection-background-color: #D0E4F7;
    border: 1px solid #BBBBBB;
}

QPushButton {
    background-color: #E0E0E0;
    color: #222222;
    border: 1px solid #BBBBBB;
    border-radius: 3px;
    padding: 5px 14px;
    min-width: 80px;
}
QPushButton:hover   { background-color: #D0D0D0; }
QPushButton:pressed { background-color: #BDBDBD; }

QPushButton#btn_export {
    background-color: #D6EAD6;
    border: 1px solid #99BB99;
    color: #1A4A1A;
}
QPushButton#btn_export:hover { background-color: #C3DCC3; }

QPushButton#btn_prev, QPushButton#btn_next {
    min-width: 30px;
    padding: 4px 8px;
}

QTableWidget {
    background-color: #FFFFFF;
    color: #222222;
    gridline-color: #E0E0E0;
    border: 1px solid #CCCCCC;
    alternate-background-color: #F9F9F9;
}
QHeaderView::section {
    background-color: #EEEEEE;
    color: #333333;
    font-weight: bold;
    padding: 5px 4px;
    border: none;
    border-right: 1px solid #DDDDDD;
    border-bottom: 1px solid #CCCCCC;
}
QTableWidget::item:selected {
    background-color: #D0E4F7;
    color: #111111;
}
QScrollBar:vertical {
    background: #F0F0F0;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #BBBBBB;
    border-radius: 4px;
    min-height: 24px;
}
QScrollBar:horizontal {
    background: #F0F0F0;
    height: 8px;
}
QScrollBar::handle:horizontal {
    background: #BBBBBB;
    border-radius: 4px;
}
QSplitter::handle {
    background-color: #DDDDDD;
    width: 2px;
}
"""


class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Supermarket Sales Dashboard")
        self.resize(1280, 800)
        self.setStyleSheet(STYLESHEET)

        csv_path    = Path(__file__).parent / "data" / "SuperMarket_Analysis.csv"
        self.df_raw = load_data(csv_path)
        self.df     = self.df_raw.copy()

        self._cached_data: dict = {}
        self._current_page = 0

        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(200)
        self._debounce.timeout.connect(self._refresh_all)

        self._build_ui()
        self._refresh_all()

    # ------------------------------------------------------------------
    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        vbox = QVBoxLayout(root)
        vbox.setContentsMargins(12, 10, 12, 8)
        vbox.setSpacing(8)

        # ── Judul ──────────────────────────────────────────────────
        lbl_title = QLabel("Supermarket Sales Dashboard")
        lbl_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        lbl_title.setStyleSheet("color: #111111;")

        lbl_sub = QLabel(
            "Sumber: Kaggle — Supermarket Sales Analysis  |  "
            "1000 transaksi, 3 Cabang, Jan–Mar 2019"
        )
        lbl_sub.setStyleSheet("color: #888888; font-size: 11px;")

        vbox.addWidget(lbl_title)
        vbox.addWidget(lbl_sub)

        # ── KPI ────────────────────────────────────────────────────
        kpi_box = QGroupBox("Ringkasan")
        kpi_row = QHBoxLayout(kpi_box)
        kpi_row.setSpacing(16)
        kpi_row.setContentsMargins(12, 8, 12, 8)

        self.kpi_labels = {}
        kpi_defs = [
            ("total_revenue", "Total Revenue (MMK)"),
            ("total_gross",   "Gross Income (MMK)"),
            ("avg_rating",    "Rata-rata Rating"),
            ("total_tx",      "Jumlah Transaksi"),
        ]
        for i, (key, title) in enumerate(kpi_defs):
            col = QVBoxLayout()
            col.setSpacing(2)
            lbl_t = QLabel(title)
            lbl_t.setStyleSheet("color: #666666; font-size: 11px;")
            lbl_v = QLabel("—")
            lbl_v.setFont(QFont("Segoe UI", 15, QFont.Bold))
            lbl_v.setStyleSheet("color: #111111;")
            col.addWidget(lbl_t)
            col.addWidget(lbl_v)
            self.kpi_labels[key] = lbl_v
            kpi_row.addLayout(col)

            if i < len(kpi_defs) - 1:
                sep = QFrame()
                sep.setFrameShape(QFrame.VLine)
                sep.setStyleSheet("color: #DDDDDD;")
                kpi_row.addWidget(sep)

        kpi_row.addStretch()
        vbox.addWidget(kpi_box)

        # ── Filter ─────────────────────────────────────────────────
        filter_box = QGroupBox("Filter")
        row_f = QHBoxLayout(filter_box)
        row_f.setContentsMargins(12, 8, 12, 8)
        row_f.setSpacing(10)

        row_f.addWidget(QLabel("Branch:"))
        self.cb_branch = QComboBox()
        self.cb_branch.addItems(get_unique_values(self.df_raw, "Branch"))
        self.cb_branch.currentTextChanged.connect(self._debounce.start)
        row_f.addWidget(self.cb_branch)

        row_f.addWidget(QLabel("Customer Type:"))
        self.cb_ctype = QComboBox()
        self.cb_ctype.addItems(get_unique_values(self.df_raw, "Customer type"))
        self.cb_ctype.currentTextChanged.connect(self._debounce.start)
        row_f.addWidget(self.cb_ctype)

        row_f.addWidget(QLabel("Gender:"))
        self.cb_gender = QComboBox()
        self.cb_gender.addItems(get_unique_values(self.df_raw, "Gender"))
        self.cb_gender.currentTextChanged.connect(self._debounce.start)
        row_f.addWidget(self.cb_gender)

        row_f.addWidget(QLabel("Jenis Chart:"))
        self.cb_chart = QComboBox()
        self.cb_chart.addItems(["Bar Chart", "Line Chart", "Pie Chart", "Grouped Bar"])
        self.cb_chart.currentTextChanged.connect(self._redraw_chart_only)
        row_f.addWidget(self.cb_chart)

        row_f.addStretch()

        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self._refresh_all)
        row_f.addWidget(btn_refresh)

        btn_export = QPushButton("Export Chart")
        btn_export.setObjectName("btn_export")
        btn_export.clicked.connect(self._export_chart)
        row_f.addWidget(btn_export)

        vbox.addWidget(filter_box)

        # ── Konten: Chart + Tabel ───────────────────────────────────
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(3)

        self.chart_widget = SalesChartWidget()
        self.chart_widget.setMinimumWidth(360)
        splitter.addWidget(self.chart_widget)

        right = QWidget()
        right_v = QVBoxLayout(right)
        right_v.setContentsMargins(0, 0, 0, 0)
        right_v.setSpacing(4)

        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.setMinimumWidth(300)
        right_v.addWidget(self.table)

        row_page = QHBoxLayout()
        row_page.setSpacing(4)
        self.btn_prev = QPushButton("<")
        self.btn_prev.setObjectName("btn_prev")
        self.btn_prev.clicked.connect(self._prev_page)
        self.btn_next = QPushButton(">")
        self.btn_next.setObjectName("btn_next")
        self.btn_next.clicked.connect(self._next_page)
        self.lbl_page = QLabel()
        self.lbl_page.setStyleSheet("color: #888888; font-size: 11px;")
        row_page.addWidget(self.btn_prev)
        row_page.addWidget(self.lbl_page)
        row_page.addWidget(self.btn_next)
        row_page.addStretch()
        right_v.addLayout(row_page)

        splitter.addWidget(right)
        splitter.setSizes([700, 500])
        vbox.addWidget(splitter, stretch=1)

        # ── Status bar ─────────────────────────────────────────────
        self.lbl_status = QLabel()
        self.lbl_status.setStyleSheet("color: #999999; font-size: 11px;")
        vbox.addWidget(self.lbl_status)

    # ------------------------------------------------------------------
    def _refresh_all(self):
        self.df = filter_data(
            self.df_raw,
            self.cb_branch.currentText(),
            self.cb_ctype.currentText(),
            self.cb_gender.currentText(),
        )

        kpi = get_kpi(self.df)
        self.kpi_labels["total_revenue"].setText(f"{kpi['total_revenue']:,.0f}")
        self.kpi_labels["total_gross"].setText(f"{kpi['total_gross']:,.0f}")
        self.kpi_labels["avg_rating"].setText(f"{kpi['avg_rating']:.2f} / 10")
        self.kpi_labels["total_tx"].setText(f"{kpi['total_tx']:,}")

        self._cached_data = {
            "by_product":        summarize_by_product_line(self.df),
            "by_payment":        summarize_by_payment(self.df),
            "by_date":           summarize_by_date(self.df),
            "by_gender_product": summarize_by_gender_product(self.df),
        }

        self.chart_widget.plot(self.cb_chart.currentText(), self._cached_data)

        self._current_page = 0
        self._update_table()

        now = datetime.now().strftime("%H:%M:%S")
        self.lbl_status.setText(
            f"Menampilkan {len(self.df):,} dari {len(self.df_raw):,} transaksi  |  "
            f"Diperbarui: {now}"
        )

    def _redraw_chart_only(self):
        if not self._cached_data:
            self._refresh_all()
            return
        self.chart_widget.plot(self.cb_chart.currentText(), self._cached_data)

    # ------------------------------------------------------------------
    def _update_table(self):
        show_cols   = ["Branch", "Gender", "Product line",
                       "Quantity", "Sales", "Payment", "Rating", "Date"]
        col_headers = ["Branch", "Gender", "Produk",
                       "Qty", "Total Sales", "Pembayaran", "Rating", "Tanggal"]

        total       = len(self.df)
        total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
        self._current_page = max(0, min(self._current_page, total_pages - 1))

        start   = self._current_page * PAGE_SIZE
        end     = min(start + PAGE_SIZE, total)
        df_page = self.df[show_cols].iloc[start:end].reset_index(drop=True)

        self.table.setUpdatesEnabled(False)
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(df_page))
        self.table.setColumnCount(len(show_cols))
        self.table.setHorizontalHeaderLabels(col_headers)

        for row_i, row in df_page.iterrows():
            for col_i, col in enumerate(show_cols):
                val = row[col]
                if col == "Sales":
                    display = f"{val:,.2f}"
                elif col == "Rating":
                    display = f"{val:.1f}"
                elif col == "Date":
                    display = val.strftime("%d %b %Y")
                else:
                    display = str(val)

                item = QTableWidgetItem(display)
                item.setTextAlignment(Qt.AlignCenter)

                if col == "Sales":
                    item.setForeground(QColor("#1A6A1A"))
                if col == "Rating" and isinstance(val, float) and val >= 8.0:
                    item.setForeground(QColor("#8B6000"))

                self.table.setItem(row_i, col_i, item)

        self.table.setSortingEnabled(True)
        self.table.setUpdatesEnabled(True)

        self.lbl_page.setText(
            f"Halaman {self._current_page + 1}/{total_pages}  "
            f"(baris {start + 1}–{end} dari {total})"
        )
        self.btn_prev.setEnabled(self._current_page > 0)
        self.btn_next.setEnabled(self._current_page < total_pages - 1)

    def _prev_page(self):
        if self._current_page > 0:
            self._current_page -= 1
            self._update_table()

    def _next_page(self):
        total_pages = max(1, (len(self.df) + PAGE_SIZE - 1) // PAGE_SIZE)
        if self._current_page < total_pages - 1:
            self._current_page += 1
            self._update_table()

    # ------------------------------------------------------------------
    def _export_chart(self):
        default_name = (
            f"chart_{self.cb_chart.currentText().replace(' ', '_').lower()}"
            f"_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        )
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Simpan Chart", default_name,
            "PNG Image (*.png);;All Files (*)",
        )
        if file_path:
            self.chart_widget.figure.savefig(
                file_path, dpi=150, bbox_inches="tight",
                facecolor=self.chart_widget.figure.get_facecolor(),
            )
            self.lbl_status.setText(f"Chart disimpan: {file_path}")
