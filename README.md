# 🏷️ Label Undangan 103

A desktop application for printing **invitation address labels** (No. 103) with a **3-column × 4-row layout** on custom 201 × 137 mm landscape paper — 12 labels per sheet. Built with Python, PySide6, and SQLite.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-6.x-green?logo=qt&logoColor=white)](https://doc.qt.io/qtforpython/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ✨ Features

- **Label layout** — 3 columns × 4 rows = **12 labels per sheet**, perfectly fitted to 201 × 137 mm landscape paper
- **Auto-calculated label dimensions** — label size is derived from paper dimensions and margins to ensure pixel-perfect alignment
- **Guest list management** — add, edit, and delete guest entries (name + address) via an inline-editable table
- **Auto-save** — all data is persisted automatically to a local SQLite database (`tamu.db`) on every change
- **Print preview** — review the full label layout before sending to the printer
- **High-resolution printing** — uses `QPrinter.HighResolution` mode for crisp output
- **Custom paper size** — programmatically sets a 201 × 137 mm landscape page using `QPageSize` and `QPageLayout`
- **Charcoal dark theme** — modern dark UI styled with Qt Style Sheets (QSS)

---

## 📐 Label Specifications

| Property | Value |
|---|---|
| Paper size | 201 mm × 137 mm (Landscape) |
| Layout | 3 columns × 4 rows |
| Labels per sheet | 12 |
| Label width | ~59.67 mm *(auto-calculated)* |
| Label height | 31.75 mm *(auto-calculated)* |
| Top margin | 5 mm |
| Left margin | 8 mm |
| Column gap | 3 mm |
| Row gap | 0 mm |

> Label dimensions are computed automatically from the paper size and margin constants — no manual measurement needed.

---

## 🖥️ Screenshots

<img width="1536" height="2752" alt="Gemini_Generated_Image_1qm2ai1qm2ai1qm2" src="https://github.com/user-attachments/assets/3bb13721-0eee-4ce4-a851-52fe1b6cb1c2" />

---

## 🚀 Getting Started

### Prerequisites

- Python **3.10** or later
- pip

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/danx123/label-undangan.git
   cd label-undangan
   ```

2. **Install dependencies**

   ```bash
   pip install PySide6
   ```

3. **Run the application**

   ```bash
   python label_undangan_103.py
   ```

---

## 📖 Usage

1. **Add guests** — click **➕ Tambah Baris** to add a new row, then type the guest's name and address directly in the table.
2. **Edit entries** — double-click any cell to edit it. Changes are saved automatically.
3. **Delete rows** — select one or more rows and click **🗑️ Hapus Baris**.
4. **Clear all** — click **🧹 Clear All** to remove all entries (confirmation required).
5. **Preview** — click **🔍 Preview** to open the print preview dialog and verify the label layout.
6. **Print** — click **🖨️ Cetak** to open the printer dialog and send the job.

---

## 🗂️ Project Structure

```
label-undangan/
├── label_undangan_103.py   # Main application (single-file)
├── tamu.db                 # SQLite database (auto-created on first run)
└── README.md
```

### Key Components

| Class | Responsibility |
|---|---|
| `DatabaseManager` | SQLite CRUD — load, save, and clear guest data |
| `LabelPrinter` | All painting logic — converts mm to printer dots, draws borders and text |
| `MainWindow` | PySide6 UI — table, buttons, status bar, print dialogs |

---

## ⚙️ Configuration

All layout constants are defined at the top of `label_undangan_103.py` and can be adjusted without touching the UI or printing logic:

```python
PAPER_WIDTH_MM   = 201.0   # Custom paper width (mm)
PAPER_HEIGHT_MM  = 137.0   # Custom paper height (mm)
COLS_PER_PAGE    = 3       # Number of label columns
ROWS_PER_PAGE    = 4       # Number of label rows
MARGIN_TOP_MM    = 5.0     # Top margin (mm)
MARGIN_LEFT_MM   = 8.0     # Left margin (mm)
GAP_COL_MM       = 3.0     # Gap between columns (mm)
GAP_ROW_MM       = 0.0     # Gap between rows (mm)
```

Label width and height are **auto-calculated** from these values, so changing the paper size or margins will automatically refit the labels.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| GUI framework | PySide6 (Qt 6) |
| Printing | `QPrinter`, `QPrintPreviewDialog`, `QPageLayout` |
| Database | SQLite 3 (via `sqlite3` stdlib) |
| Styling | Qt Style Sheets (QSS) — Charcoal dark theme |

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 🙏 Acknowledgements

- [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/) — GUI and printing framework
- Label No. 103 specification based on standard Indonesian invitation label sheets
