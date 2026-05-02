"""
Aplikasi Cetak Label Undangan No. 103
=====================================
Aplikasi desktop untuk mencetak label undangan dengan layout 3 kolom x 4 baris
pada kertas custom 201mm x 137mm Landscape (12 label per lembar), menggunakan PySide6 dan SQLite.

Spesifikasi Label 103:
- Ukuran kertas    : 201mm x 137mm (Landscape)
- Ukuran per label : 57mm x 31.75mm (lebar x tinggi)
- Layout           : 3 kolom x 4 baris = 12 label per lembar
- Margin atas      : 5 mm
- Margin kiri      : 8 mm
- Jarak antar kolom: 3 mm
- Jarak antar baris: 0 mm

CHANGELOG v3:
- FIX: QPrinter.PageSize   → QPageSize(QPageSize.PageSizeId.A4)
- FIX: QPrinter.Orientation → QPageLayout.Orientation.Portrait
- NEW: Tema Charcoal (dark) via QSS global
- NEW: Ukuran kertas custom 201x137mm Landscape, layout 3 kolom x 4 baris
"""
import os
import sys
import sqlite3

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QLabel, QMessageBox, QFrame, QStatusBar,
    QGroupBox, QAbstractItemView
)
from PySide6.QtPrintSupport import QPrinter, QPrintPreviewDialog, QPrintDialog
from PySide6.QtGui import (
    QPainter, QFont, QColor, QPen, QPageSize, QPageLayout, QIcon
)
from PySide6.QtCore import Qt, QRectF, QMarginsF

# ══════════════════════════════════════════════════════════════════════════════
#  KONSTANTA LABEL 103
# ══════════════════════════════════════════════════════════════════════════════
MM_TO_INCH = 1.0 / 25.4          # konversi milimeter → inci

# Ukuran kertas custom (Landscape): lebar 201mm x tinggi 137mm
PAPER_WIDTH_MM   = 201.0
PAPER_HEIGHT_MM  = 137.0

# Margin & gap standar (semua dalam mm)
MARGIN_TOP_MM    = 5.0
MARGIN_LEFT_MM   = 8.0
GAP_COL_MM       = 3.0           # jarak antar kolom
GAP_ROW_MM       = 0.0           # tidak ada jarak antar baris

COLS_PER_PAGE    = 3             # jumlah kolom per lembar
ROWS_PER_PAGE    = 4             # jumlah baris per lembar
LABELS_PER_PAGE  = COLS_PER_PAGE * ROWS_PER_PAGE   # = 12

# Hitung otomatis ukuran label agar pas di kertas
# Lebar label = (lebar kertas - 2×margin kiri - (kolom-1)×gap_kolom) / kolom
# Tinggi label = (tinggi kertas - 2×margin atas) / baris
LABEL_WIDTH_MM   = round(
    (PAPER_WIDTH_MM - 2 * MARGIN_LEFT_MM - (COLS_PER_PAGE - 1) * GAP_COL_MM) / COLS_PER_PAGE,
    2
)   # = (201 - 16 - 6) / 3 = 59.67 mm
LABEL_HEIGHT_MM  = round(
    (PAPER_HEIGHT_MM - 2 * MARGIN_TOP_MM) / ROWS_PER_PAGE,
    2
)   # = (137 - 10) / 4 = 31.75 mm


# ══════════════════════════════════════════════════════════════════════════════
#  CHARCOAL QSS THEME
# ══════════════════════════════════════════════════════════════════════════════
CHARCOAL_QSS = """
/* ── Global ─────────────────────────────────────────────────────────────── */
QMainWindow, QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
}

/* ── Header label ────────────────────────────────────────────────────────── */
QLabel#header {
    font-size: 15px;
    font-weight: bold;
    color: #89b4fa;
    padding: 8px 0 4px 0;
    letter-spacing: 0.5px;
}

/* ── Info label ──────────────────────────────────────────────────────────── */
QLabel#info {
    font-size: 11px;
    color: #6c7086;
    padding: 0 0 6px 0;
}

/* ── Separator ───────────────────────────────────────────────────────────── */
QFrame#separator {
    color: #313244;
    max-height: 1px;
}

/* ── GroupBox ────────────────────────────────────────────────────────────── */
QGroupBox {
    font-weight: bold;
    color: #89b4fa;
    border: 1px solid #313244;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 8px;
    background-color: #181825;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #89b4fa;
}

/* ── TableWidget ─────────────────────────────────────────────────────────── */
QTableWidget {
    background-color: #181825;
    border: 1px solid #313244;
    border-radius: 4px;
    gridline-color: #313244;
    color: #cdd6f4;
    selection-background-color: #45475a;
    selection-color: #cba6f7;
    alternate-background-color: #1e1e2e;
    outline: none;
}
QTableWidget::item {
    padding: 4px 8px;
    border: none;
}
QTableWidget::item:selected {
    background-color: #45475a;
    color: #cba6f7;
}

/* ── Header kolom tabel ──────────────────────────────────────────────────── */
QHeaderView::section {
    background-color: #313244;
    color: #89b4fa;
    padding: 6px 8px;
    border: none;
    border-right: 1px solid #45475a;
    font-weight: bold;
    font-size: 12px;
}
QHeaderView::section:last {
    border-right: none;
}

/* ── Scrollbar vertikal ──────────────────────────────────────────────────── */
QScrollBar:vertical {
    background: #181825;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #45475a;
    border-radius: 5px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #585b70; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }

/* ── Scrollbar horizontal ────────────────────────────────────────────────── */
QScrollBar:horizontal {
    background: #181825;
    height: 10px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background: #45475a;
    border-radius: 5px;
    min-width: 20px;
}
QScrollBar::handle:horizontal:hover { background: #585b70; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }

/* ── Tombol Tambah Baris ─────────────────────────────────────────────────── */
QPushButton#btnTambah {
    background-color: #a6e3a1;
    color: #1e1e2e;
    border: none;
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: bold;
    font-size: 12px;
}
QPushButton#btnTambah:hover   { background-color: #b9f0b4; }
QPushButton#btnTambah:pressed { background-color: #89d98c; }

/* ── Tombol Hapus Baris ──────────────────────────────────────────────────── */
QPushButton#btnHapus {
    background-color: #f38ba8;
    color: #1e1e2e;
    border: none;
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: bold;
    font-size: 12px;
}
QPushButton#btnHapus:hover   { background-color: #f5a0b8; }
QPushButton#btnHapus:pressed { background-color: #e07090; }

/* ── Tombol Clear All ────────────────────────────────────────────────────── */
QPushButton#btnClear {
    background-color: #fab387;
    color: #1e1e2e;
    border: none;
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: bold;
    font-size: 12px;
}
QPushButton#btnClear:hover   { background-color: #fcc09a; }
QPushButton#btnClear:pressed { background-color: #e8956a; }

/* ── Tombol Preview ──────────────────────────────────────────────────────── */
QPushButton#btnPreview {
    background-color: #89b4fa;
    color: #1e1e2e;
    border: none;
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: bold;
    font-size: 12px;
}
QPushButton#btnPreview:hover   { background-color: #a0c4ff; }
QPushButton#btnPreview:pressed { background-color: #6a9ee0; }

/* ── Tombol Cetak ────────────────────────────────────────────────────────── */
QPushButton#btnCetak {
    background-color: #cba6f7;
    color: #1e1e2e;
    border: none;
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: bold;
    font-size: 12px;
}
QPushButton#btnCetak:hover   { background-color: #d8bcff; }
QPushButton#btnCetak:pressed { background-color: #b08de0; }

/* ── Status Bar ──────────────────────────────────────────────────────────── */
QStatusBar {
    background-color: #181825;
    color: #6c7086;
    font-size: 11px;
    border-top: 1px solid #313244;
    padding: 2px 8px;
}

/* ── MessageBox ──────────────────────────────────────────────────────────── */
QMessageBox {
    background-color: #1e1e2e;
    color: #cdd6f4;
}
QMessageBox QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 5px;
    padding: 5px 14px;
    min-width: 60px;
}
QMessageBox QPushButton:hover { background-color: #45475a; }

/* ── PrintPreviewDialog toolbar ─────────────────────────────────────────── */
QPrintPreviewDialog QToolBar {
    background-color: #313244;
    border-bottom: 1px solid #45475a;
    spacing: 4px;
    padding: 2px;
}
QPrintPreviewDialog QToolButton {
    background-color: transparent;
    color: #cdd6f4;
    border: none;
    border-radius: 4px;
    padding: 4px;
}
QPrintPreviewDialog QToolButton:hover { background-color: #45475a; }
"""


# ══════════════════════════════════════════════════════════════════════════════
#  DATABASE MANAGER
# ══════════════════════════════════════════════════════════════════════════════
class DatabaseManager:
    """Mengelola penyimpanan data tamu menggunakan SQLite."""

    def __init__(self, db_path: str = "tamu.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Buat tabel jika belum ada."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tamu (
                    id      INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama    TEXT NOT NULL DEFAULT '',
                    alamat  TEXT NOT NULL DEFAULT ''
                )
            """)
            conn.commit()

    def load_all(self) -> list[tuple]:
        """Kembalikan semua baris (id, nama, alamat) diurutkan by id."""
        with sqlite3.connect(self.db_path) as conn:
            return conn.execute(
                "SELECT id, nama, alamat FROM tamu ORDER BY id"
            ).fetchall()

    def save_all(self, rows: list[tuple]):
        """
        Simpan ulang seluruh data (DELETE → INSERT batch).
        rows: list of (nama, alamat)
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM tamu")
            conn.executemany(
                "INSERT INTO tamu (nama, alamat) VALUES (?, ?)", rows
            )
            conn.commit()


# ══════════════════════════════════════════════════════════════════════════════
#  PRINTER / PAINTER LOGIC  (dipisah dari UI)
# ══════════════════════════════════════════════════════════════════════════════
class LabelPrinter:
    """
    Semua logika pencetakan label undangan No. 103.
    Kelas ini tidak bergantung pada UI MainWindow sama sekali.
    """

    @staticmethod
    def mm_to_dots(mm: float, dpi: int) -> float:
        """Konversi milimeter → dots berdasarkan resolusi printer (DPI)."""
        return mm * MM_TO_INCH * dpi

    @staticmethod
    def print_labels(printer: QPrinter, data: list[tuple]):
        """
        Cetak semua label ke `printer`.

        Args:
            printer : QPrinter yang sudah dikonfigurasi kertas custom 201x137mm Landscape
            data    : list of (nama: str, alamat: str)
        """
        painter = QPainter()
        if not painter.begin(printer):
            return  # gagal memulai painting

        dpi = printer.resolution()

        # ── Konversi semua dimensi label ke dots (piksel printer) ──────────
        label_w  = LabelPrinter.mm_to_dots(LABEL_WIDTH_MM,  dpi)
        label_h  = LabelPrinter.mm_to_dots(LABEL_HEIGHT_MM, dpi)
        margin_t = LabelPrinter.mm_to_dots(MARGIN_TOP_MM,   dpi)
        margin_l = LabelPrinter.mm_to_dots(MARGIN_LEFT_MM,  dpi)
        gap_col  = LabelPrinter.mm_to_dots(GAP_COL_MM,      dpi)
        gap_row  = LabelPrinter.mm_to_dots(GAP_ROW_MM,      dpi)
        padding  = LabelPrinter.mm_to_dots(2.0,              dpi)

        # ── Font untuk konten label ────────────────────────────────────────
        # Semua teks (Nama, "Di", Alamat) menggunakan ukuran font yang sama (8pt)
        # Nama   → Bold
        # "Di"   → Italic
        # Alamat → Regular
        FONT_SIZE   = 8
        font_name = QFont("Arial", FONT_SIZE, QFont.Weight.Bold)
        font_di   = QFont("Arial", FONT_SIZE, QFont.Weight.Bold)
        #font_di.setItalic(True)
        font_addr = QFont("Arial", FONT_SIZE, QFont.Weight.Bold)

        # ── Pen untuk border dan teks ──────────────────────────────────────
        pen_border = QPen(QColor(160, 160, 160), 0.5)
        pen_text   = QPen(Qt.GlobalColor.black)

        total = len(data)
        idx   = 0           # indeks label global (0-based)

        while idx < total:
            # ── Loop BARIS: row = 0 … ROWS_PER_PAGE-1 ─────────────────────
            for row in range(ROWS_PER_PAGE):

                # ── Loop KOLOM: col = 0 … COLS_PER_PAGE-1 ─────────────────
                for col in range(COLS_PER_PAGE):

                    if idx >= total:
                        break           # data habis sebelum halaman penuh

                    # ┌──────────────────────────────────────────────────────┐
                    # │  KALKULASI KOORDINAT X (sumbu horizontal)            │
                    # │                                                      │
                    # │  x = margin_kiri                                     │
                    # │      + col × (lebar_label + jarak_antar_kolom)       │
                    # │                                                      │
                    # │  col=0 → label kolom KIRI  (x = margin_l)           │
                    # │  col=1 → label kolom KANAN                           │
                    # │          (x = margin_l + label_w + gap_col)          │
                    # └──────────────────────────────────────────────────────┘
                    x = margin_l + col * (label_w + gap_col)

                    # ┌──────────────────────────────────────────────────────┐
                    # │  KALKULASI KOORDINAT Y (sumbu vertikal)              │
                    # │                                                      │
                    # │  y = margin_atas                                     │
                    # │      + row × (tinggi_label + jarak_antar_baris)      │
                    # │                                                      │
                    # │  row=0 → baris PERTAMA paling atas  (y = margin_t)  │
                    # │  row=5 → baris KEENAM  paling bawah                  │
                    # └──────────────────────────────────────────────────────┘
                    y = margin_t + row * (label_h + gap_row)

                    # ── Gambar border label (garis tipis abu-abu) ──────────
                    painter.setPen(pen_border)
                    painter.drawRect(QRectF(x, y, label_w, label_h))

                    # ── Ambil data tamu dari list ──────────────────────────
                    nama, alamat = data[idx]

                    # ── Area dalam label dikurangi padding sisi ────────────
                    inner = QRectF(
                        x + padding,
                        y + padding,
                        label_w - 2 * padding,
                        label_h - 2 * padding
                    )

                    # ── Hitung tinggi satu baris teks berdasarkan font ────
                    # Semua font berukuran sama, pakai font_name sebagai acuan
                    fm         = painter.fontMetrics()
                    # set font sementara untuk mendapat ukuran akurat
                    painter.setFont(font_name)
                    fm         = painter.fontMetrics()
                    line_h     = fm.height()        # tinggi 1 baris (dots)
                    inner_h    = inner.height()

                    # ── Pembagian area vertikal: 3 zona sejajar ───────────
                    # Zona 1 (NAMA)  : 33% area dalam
                    # Zona 2 ("Di")  : 15% area dalam — label petunjuk alamat
                    # Zona 3 (ALAMAT): 52% area dalam
                    h_nama  = inner_h * 0.33
                    h_di    = inner_h * 0.15
                    h_alamat= inner_h * 0.52

                    rect_nama = QRectF(
                        inner.x(),
                        inner.y(),
                        inner.width(),
                        h_nama
                    )
                    rect_di = QRectF(
                        inner.x(),
                        inner.y() + h_nama,
                        inner.width(),
                        h_di
                    )
                    rect_alamat = QRectF(
                        inner.x(),
                        inner.y() + h_nama + h_di,
                        inner.width(),
                        h_alamat
                    )

                    # ── Cetak NAMA: bold, center, rata bawah zona ─────────
                    painter.setPen(pen_text)
                    painter.setFont(font_name)
                    painter.drawText(
                        rect_nama,
                        Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom,
                        nama
                    )

                    # ── Cetak "Di": italic, center horizontal & vertikal ──
                    painter.setFont(font_di)
                    painter.drawText(
                        rect_di,
                        Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter,
                        "Di"
                    )

                    # ── Cetak ALAMAT: regular, center-H, atas, word-wrap ──
                    painter.setFont(font_addr)
                    painter.drawText(
                        rect_alamat,
                        Qt.AlignmentFlag.AlignHCenter
                        | Qt.AlignmentFlag.AlignTop
                        | Qt.TextFlag.TextWordWrap,
                        alamat
                    )

                    idx += 1    # maju ke label berikutnya

                if idx >= total:
                    break       # keluar dari loop baris lebih awal

            # ── Tambah halaman baru jika masih ada data tersisa ────────────
            if idx < total:
                printer.newPage()

        painter.end()


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN WINDOW  (UI)
# ══════════════════════════════════════════════════════════════════════════════
class MainWindow(QMainWindow):
    """Jendela utama aplikasi cetak label undangan No. 103."""

    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self._setup_window()
        self._setup_ui()
        self._load_data_from_db()

    # ── Setup jendela ────────────────────────────────────────────────────────
    def _setup_window(self):
        self.setWindowTitle("Cetak Label Undangan No. 103  (201×137mm Landscape) - Macan Angkasa")
        self.setMinimumSize(800, 560)
        self.resize(960, 660)
        icon_path = "label.ico"
        if hasattr(sys, "_MEIPASS"):
            icon_path = os.path.join(sys._MEIPASS, icon_path)
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

    # ── Bangun UI ────────────────────────────────────────────────────────────
    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(18, 14, 18, 10)
        root.setSpacing(8)

        # ── Header ────────────────────────────────────────────────────────
        header = QLabel(
            "🏷️  Label Undangan No. 103  —  3 Kolom × 4 Baris  —  12 Label / Lembar  (201×137mm Landscape)"
        )
        header.setObjectName("header")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(header)

        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.Shape.HLine)
        root.addWidget(sep)

        info = QLabel(
            f"Kertas: 201×137mm Landscape  │  Label: {LABEL_WIDTH_MM}×{LABEL_HEIGHT_MM}mm  │  "
            "Margin atas: 5mm  │  Margin kiri: 8mm  │  Gap kolom: 3mm  │  Auto-save → tamu.db"
        )
        info.setObjectName("info")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(info)

        # ── Group: Tabel ──────────────────────────────────────────────────
        grp = QGroupBox("  Daftar Tamu")
        grp_layout = QVBoxLayout(grp)
        grp_layout.setContentsMargins(10, 10, 10, 10)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Nama Tamu", "Alamat Lengkap"])
        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked |
            QAbstractItemView.EditTrigger.SelectedClicked
        )
        self.table.verticalHeader().setDefaultSectionSize(28)
        self.table.itemChanged.connect(self._auto_save)
        grp_layout.addWidget(self.table)
        root.addWidget(grp)

        # ── Tombol Aksi ───────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.btn_add     = self._make_btn("➕  Tambah Baris", "btnTambah",  self._add_row)
        self.btn_del     = self._make_btn("🗑️  Hapus Baris",  "btnHapus",   self._delete_row)
        self.btn_clear   = self._make_btn("🧹  Clear All",    "btnClear",   self._clear_all)
        self.btn_preview = self._make_btn("🔍  Preview",      "btnPreview", self._show_preview)
        self.btn_print   = self._make_btn("🖨️  Cetak",        "btnCetak",   self._do_print)

        for btn in (self.btn_add, self.btn_del, self.btn_clear):
            btn_row.addWidget(btn)
        btn_row.addStretch()
        for btn in (self.btn_preview, self.btn_print):
            btn_row.addWidget(btn)

        root.addLayout(btn_row)

        # ── Status Bar ────────────────────────────────────────────────────
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self._update_status()

    def _make_btn(self, text: str, obj_name: str, slot) -> QPushButton:
        btn = QPushButton(text)
        btn.setObjectName(obj_name)
        btn.setMinimumHeight(36)
        btn.clicked.connect(slot)
        return btn

    # ── Operasi Tabel ─────────────────────────────────────────────────────────
    def _add_row(self):
        """Tambahkan satu baris kosong dan langsung aktifkan edit."""
        r = self.table.rowCount()
        self.table.insertRow(r)
        self.table.setItem(r, 0, QTableWidgetItem(""))
        self.table.setItem(r, 1, QTableWidgetItem(""))
        self.table.editItem(self.table.item(r, 0))
        self._update_status()

    def _delete_row(self):
        """Hapus baris yang dipilih (bisa multi-select)."""
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.information(self, "Info", "Pilih baris yang ingin dihapus.")
            return
        rows = sorted({item.row() for item in selected}, reverse=True)
        for r in rows:
            self.table.removeRow(r)
        self._auto_save()

    def _clear_all(self):
        """Hapus semua baris setelah konfirmasi pengguna."""
        if self.table.rowCount() == 0:
            return
        reply = QMessageBox.question(
            self, "Konfirmasi", "Hapus semua data tamu?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.table.setRowCount(0)
            self._auto_save()

    # ── Database ──────────────────────────────────────────────────────────────
    def _load_data_from_db(self):
        """Isi tabel dari SQLite saat aplikasi pertama kali dibuka."""
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        for _, nama, alamat in self.db.load_all():
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(nama))
            self.table.setItem(r, 1, QTableWidgetItem(alamat))
        self.table.blockSignals(False)
        self._update_status()

    def _auto_save(self):
        """Simpan seluruh isi tabel ke SQLite setiap ada perubahan."""
        self.db.save_all(self._get_table_data())
        self._update_status()

    def _get_table_data(self) -> list[tuple]:
        """Ambil semua data dari tabel sebagai list of (nama, alamat)."""
        result = []
        for r in range(self.table.rowCount()):
            nama   = (self.table.item(r, 0) or QTableWidgetItem("")).text().strip()
            alamat = (self.table.item(r, 1) or QTableWidgetItem("")).text().strip()
            if nama or alamat:      # lewati baris yang benar-benar kosong
                result.append((nama, alamat))
        return result

    def _update_status(self):
        n     = self.table.rowCount()
        pages = max(1, (n + LABELS_PER_PAGE - 1) // LABELS_PER_PAGE) if n else 0
        self.status_bar.showMessage(
            f"  Total tamu: {n}  │  Estimasi halaman: {pages}  │  "
            f"Data tersimpan otomatis → tamu.db"
        )

    # ── Build Printer  ──  Custom Page Size + Landscape ─────────────────────
    def _build_printer(self) -> QPrinter:
        """
        Konfigurasi QPrinter untuk kertas custom 201mm x 137mm (Landscape).

        Kertas custom didefinisikan menggunakan QPageSize dengan QSizeF dalam mm,
        lalu disusun dalam QPageLayout dengan orientasi Landscape dan margin 0.

        Layout label: 3 kolom x 4 baris = 12 label per lembar.
        """
        from PySide6.QtCore import QSizeF

        printer = QPrinter(QPrinter.PrinterMode.HighResolution)

        # Ukuran kertas custom: lebar 201mm x tinggi 137mm
        # Landscape berarti lebar > tinggi (sudah sesuai: 201 > 137)
        custom_size = QPageSize(
            QSizeF(PAPER_WIDTH_MM, PAPER_HEIGHT_MM),
            QPageSize.Unit.Millimeter,
            "Custom 201x137mm"
        )
        layout = QPageLayout(
            custom_size,
            QPageLayout.Orientation.Landscape,          # Landscape
            QMarginsF(0.0, 0.0, 0.0, 0.0)              # margin = 0
        )
        printer.setPageLayout(layout)
        return printer

    # ── Preview ───────────────────────────────────────────────────────────────
    def _show_preview(self):
        """Tampilkan QPrintPreviewDialog sebelum cetak ke printer fisik."""
        data = self._get_table_data()
        if not data:
            QMessageBox.warning(self, "Peringatan", "Tidak ada data tamu untuk dicetak.")
            return
        printer = self._build_printer()
        dlg = QPrintPreviewDialog(printer, self)
        dlg.setWindowTitle("Preview Cetak — Label Undangan 103")
        dlg.paintRequested.connect(lambda p: LabelPrinter.print_labels(p, data))
        dlg.exec()

    # ── Cetak ─────────────────────────────────────────────────────────────────
    def _do_print(self):
        """Buka dialog pilih printer, lalu kirim job cetak."""
        data = self._get_table_data()
        if not data:
            QMessageBox.warning(self, "Peringatan", "Tidak ada data tamu untuk dicetak.")
            return
        printer = self._build_printer()
        dlg = QPrintDialog(printer, self)
        dlg.setWindowTitle("Pilih Printer")
        if dlg.exec() == QPrintDialog.DialogCode.Accepted:
            LabelPrinter.print_labels(printer, data)
            QMessageBox.information(
                self, "Selesai",
                f"✅  {len(data)} label berhasil dikirim ke printer."
            )

    # ── Close event ───────────────────────────────────────────────────────────
    def closeEvent(self, event):
        """Simpan data sebelum aplikasi ditutup."""
        self._auto_save()
        super().closeEvent(event)


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Cetak Label Undangan 103")
    app.setStyleSheet(CHARCOAL_QSS)      # ← terapkan tema Charcoal secara global
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
