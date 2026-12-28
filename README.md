# December Travel Bill Organizer 🐍

An automated Python application that extracts travel dates from multiple receipt formats, validates them, sorts them chronologically, and merges them into a single reimbursement-ready PDF.

## 🎯 Project Objective

Manually arranging travel receipts from multiple transportation providers is time-consuming and error-prone.

This project automates the entire process using Python, OCR, date extraction, sorting algorithms, and PDF processing.

## 🚀 Features

- Extracts text from PDF receipts using PyMuPDF.
- Extracts dates from Metro ticket images using Tesseract OCR.
- Supports Metro, Rapido, and Uber receipts.
- Identifies transportation providers automatically.
- Extracts travel dates and times using regular expressions.
- Validates receipts against a configurable date range.
- Sorts receipts chronologically.
- Applies provider priority for same-day receipts:
  1. Metro
  2. Rapido
  3. Uber
- Converts image receipts into PDF pages.
- Merges all receipts into one PDF.
- Generates a CSV report containing receipt sequence and metadata.
- Preserves original source files.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| PyMuPDF | PDF text extraction |
| Tesseract OCR | Image text recognition |
| Pytesseract | Python OCR integration |
| Pillow | Image processing |
| pypdf | PDF merging |
| Regular Expressions | Date and time extraction |
| CSV | Processing report |

## 📂 Project Structure

```text
DECEMBER-BILL-ORGANIZER/
├── DECBILLS/
├── OUTPUT/
├── main.py
├── debug_rapido.py
├── merge_bills.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd DECEMBER-BILL-ORGANIZER
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install Tesseract OCR separately and configure its executable path in `main.py`.

## ▶️ Usage

1. Place Metro images and Rapido/Uber PDF receipts inside `DECBILLS`.
2. Run the inspection engine:

```bash
python main.py
```

3. Generate the consolidated PDF:

```bash
python merge_bills.py
```

## 📄 Output

The application generates:

- `DECEMBER_2026_TRAVEL_BILLS.pdf` — Consolidated travel receipts.
- `FINAL_BILL_ORDER.csv` — Chronological receipt-processing report.

## 📅 Sorting Logic

Primary sorting: Travel date, ascending.

Secondary sorting: Provider priority.

Metro → Rapido → Uber.

Metro uses the Issued On date for sorting.

## 🔒 Data Privacy

Personal receipts and generated reimbursement documents are excluded from version control.

## 👨‍💻 Author

Naresh Babu Magatham

Python Automation | Robotics | Data Analytics

---

*Built to automate a real-world reimbursement workflow using Python.*