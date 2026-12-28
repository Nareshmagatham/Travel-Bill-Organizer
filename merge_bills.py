
import csv
import io
import re
from pathlib import Path
from datetime import datetime

import pymupdf as fitz
from PIL import Image
from pypdf import PdfWriter, PdfReader

from main import (
    INPUT_DIR,
    OUTPUT_DIR,
    extract_text_from_pdf,
    extract_text_from_image,
    identify_provider,
    extract_datetime,
    PROVIDER_PRIORITY,
    START_DATE,
    END_DATE
)


def inspect_all_bills():

    records = []

    files = sorted(
        f for f in INPUT_DIR.iterdir()
        if f.suffix.lower() in [".pdf", ".png", ".jpg", ".jpeg"]
    )

    print(f"\nFound {len(files)} original receipts.")

    for file in files:

        print("Checking:", file.name)

        try:
            if file.suffix.lower() == ".pdf":
                text = extract_text_from_pdf(file)

                # OCR fallback for scanned PDFs
                if not text.strip():
                    doc = fitz.open(file)

                    for page in doc:
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                        image = Image.open(
                            io.BytesIO(pix.tobytes("png"))
                        )
                        import pytesseract
                        text += pytesseract.image_to_string(image)

            else:
                text = extract_text_from_image(file)

            provider = identify_provider(text, file.name)
            travel_datetime = extract_datetime(text, provider)

            if not travel_datetime:
                raise ValueError("Travel date could not be extracted")

            date_string = travel_datetime.strftime("%Y-%m-%d")

            if not START_DATE <= date_string <= END_DATE:
                raise ValueError("Travel date outside December 1-28 range")

            if provider not in PROVIDER_PRIORITY:
                raise ValueError("Unknown provider")

            records.append({
                "file": file,
                "provider": provider,
                "datetime": travel_datetime
            })

        except Exception as error:
            print(f"FAILED: {file.name} -> {error}")

    return files, records


def create_pdf_from_image(image_path):

    """Convert one original image into a PDF in memory."""

    image = Image.open(image_path)

    if image.mode != "RGB":
        image = image.convert("RGB")

    pdf_buffer = io.BytesIO()
    image.save(pdf_buffer, format="PDF", resolution=150)
    pdf_buffer.seek(0)

    return pdf_buffer


def merge_bills():

    OUTPUT_DIR.mkdir(exist_ok=True)

    files, records = inspect_all_bills()

    print("\n========== VALIDATION ==========")
    print("Total source files:", len(files))
    print("Valid receipts:", len(records))
    print("Failed receipts:", len(files) - len(records))

    # Never generate a partial reimbursement PDF.
    if len(records) != len(files):
        print("\nMERGING CANCELLED.")
        print("Fix all failed receipts before continuing.")
        return

    # Sort by date, then provider priority, then travel time.
    records.sort(
        key=lambda item: (
            item["datetime"].date(),
            PROVIDER_PRIORITY[item["provider"]],
            item["datetime"].time(),
            item["file"].name.lower()
        )
    )

    output_pdf = OUTPUT_DIR / "DECEMBER_2026_TRAVEL_BILLS.pdf"
    report_csv = OUTPUT_DIR / "FINAL_BILL_ORDER.csv"

    writer = PdfWriter()

    try:
        with open(report_csv, "w", newline="", encoding="utf-8-sig") as csvfile:

            report = csv.writer(csvfile)

            report.writerow([
                "Sequence",
                "Travel Date",
                "Travel Time",
                "Provider",
                "Filename",
                "Pages"
            ])

            for index, record in enumerate(records, start=1):

                file = record["file"]
                provider = record["provider"]
                travel_datetime = record["datetime"]

                if file.suffix.lower() == ".pdf":

                    reader = PdfReader(str(file))
                    page_count = len(reader.pages)

                    writer.append(reader)

                else:

                    pdf_buffer = create_pdf_from_image(file)
                    reader = PdfReader(pdf_buffer)
                    page_count = len(reader.pages)

                    writer.append(reader)

                report.writerow([
                    index,
                    travel_datetime.strftime("%d-%m-%Y"),
                    travel_datetime.strftime("%I:%M %p"),
                    provider,
                    file.name,
                    page_count
                ])

                print(
                    f"{index:03d} | "
                    f"{travel_datetime:%d-%m-%Y %I:%M %p} | "
                    f"{provider:6} | {file.name}"
                )

        with open(output_pdf, "wb") as output_file:
            writer.write(output_file)

    finally:
        writer.close()

    print("\n================================")
    print("SUCCESS! PDF MERGED.")
    print("Output:", output_pdf)
    print("Order report:", report_csv)
    print("Total receipts:", len(records))
    print("Total PDF pages:", len(PdfReader(str(output_pdf)).pages))
    print("================================")


if __name__ == "__main__":
    merge_bills()
