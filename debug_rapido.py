
import fitz
from pathlib import Path

folder = Path("DECBILLS")

# Inspect the exact Rapido sample you uploaded
filename = "CAB_RECEIPT_RD17981069742224486.pdf"

file_path = folder / filename

if not file_path.exists():
    print("File not found:", file_path)
else:
    doc = fitz.open(file_path)

    print("\n========== RAPIDO PDF DEBUG ==========\n")

    for page_number, page in enumerate(doc, start=1):
        text = page.get_text("text")

        print(f"\n--- PAGE {page_number} ---")
        print(repr(text))

    print("\n========== DEBUG COMPLETED ==========")
