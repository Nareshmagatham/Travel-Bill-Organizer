
import re
import pymupdf as fitz
import pytesseract
from PIL import Image
from pathlib import Path

# ==========================================
# DECEMBER 2026 BILL ORGANIZER
# STEP 1: FILE INSPECTION
# ==========================================

BASE_DIR = Path(__file__).parent
INPUT_DIR = BASE_DIR / "DECBILLS"
OUTPUT_DIR = BASE_DIR / "OUTPUT"

START_DATE = "2026-12-01"
END_DATE = "2026-12-28"

# Change this if Tesseract is installed elsewhere.
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

PROVIDER_PRIORITY = {
    "METRO": 1,
    "RAPIDO": 2,
    "UBER": 3
}


def extract_text_from_pdf(file_path):
    """Extract text from every page of a PDF."""

    document = fitz.open(file_path)
    full_text = ""

    for page in document:
        full_text += page.get_text() + "\n"

    return full_text


def extract_text_from_image(file_path):
    """Read text from Metro PNG receipts using OCR."""

    image = Image.open(file_path)
    return pytesseract.image_to_string(image)


def identify_provider(text, filename):
    """Identify the travel provider."""

    combined = (text + " " + filename).upper()

    if "RAPIDO" in combined or "BOOKING HISTORY" in combined:
        return "RAPIDO"

    if "UBER" in combined or "THANKS FOR RIDING" in combined:
        return "UBER"

    if "METRO" in combined or "NAMMA METRO" in combined:
        return "METRO"

    return "UNKNOWN"



def extract_datetime(text, provider):
    """Extract the appropriate travel date and time."""

    from datetime import datetime

    if provider == "METRO":

        match = re.search(
            r"Issued\s*On\s*:?\s*(\d{2}-\d{2}-\d{4})"
            r"\s*,?\s*(\d{1,2}:\d{2})",
            text,
            re.IGNORECASE
        )

        if match:
            return datetime.strptime(
                match.group(1) + " " + match.group(2),
                "%d-%m-%Y %H:%M"
            )

    elif provider == "RAPIDO":

        # Rapido may place the date before the field label.
        date_pattern = (
            r"\b([A-Za-z]{3,9}\s+\d{1,2}"
            r"(?:st|nd|rd|th)?\s+\d{4},?"
            r"\s+\d{1,2}:\d{2}\s*[AP]M)\b"
        )

        matches = list(
            re.finditer(date_pattern, text, re.IGNORECASE)
        )

        # Prefer the date closest to "Time of Ride".
        label = re.search(r"Time\s+of\s+Ride", text, re.IGNORECASE)

        if matches:

            if label:
                match = min(
                    matches,
                    key=lambda m: abs(m.start() - label.start())
                )
            else:
                match = matches[0]

            date_text = re.sub(
                r"(\d+)(st|nd|rd|th)",
                r"\1",
                match.group(1),
                flags=re.IGNORECASE
            )

            for fmt in (
                "%b %d %Y, %I:%M %p",
                "%B %d %Y, %I:%M %p",
                "%b %d %Y %I:%M %p",
                "%B %d %Y %I:%M %p"
            ):
                try:
                    return datetime.strptime(date_text, fmt)
                except ValueError:
                    continue

    elif provider == "UBER":

        match = re.search(
            r"([A-Za-z]{3,9}\s+\d{1,2},\s+\d{4})"
            r"\s+(\d{1,2}:\d{2}\s*[AP]M)",
            text,
            re.IGNORECASE
        )

        if match:

            date_text = match.group(1) + " " + match.group(2)

            for fmt in (
                "%b %d, %Y %I:%M %p",
                "%B %d, %Y %I:%M %p"
            ):
                try:
                    return datetime.strptime(date_text, fmt)
                except ValueError:
                    continue

    return None


def inspect_bills():

    if not INPUT_DIR.exists():
        print("ERROR: DECBILLS folder not found!")
        return

    files = [
        f for f in INPUT_DIR.iterdir()
        if f.suffix.lower() in [".pdf", ".png", ".jpg", ".jpeg"]
    ]

    print(f"\nTotal files found: {len(files)}")
    print("-" * 65)

    records = []

    for file in files:

        print(f"\nInspecting: {file.name}")

        try:
            if file.suffix.lower() == ".pdf":
                text = extract_text_from_pdf(file)

                # OCR fallback for scanned PDFs
                if not text.strip():
                    document = fitz.open(file)
                    for page in document:
                        pix = page.get_pixmap(
                            matrix=fitz.Matrix(2, 2)
                        )
                        import io
                        image = Image.open(
                            io.BytesIO(pix.tobytes("png"))
                        )
                        text += pytesseract.image_to_string(image)

            else:
                text = extract_text_from_image(file)

            provider = identify_provider(text, file.name)
            travel_datetime = extract_datetime(text, provider)

            if travel_datetime:
                date_string = travel_datetime.strftime("%Y-%m-%d")

                if START_DATE <= date_string <= END_DATE:
                    status = "READY"
                else:
                    status = "OUTSIDE DATE RANGE"

            else:
                status = "DATE NOT FOUND"

            records.append({
                "file": file,
                "provider": provider,
                "datetime": travel_datetime,
                "status": status
            })

            print("Provider:", provider)
            print("Travel date/time:", travel_datetime)
            print("Status:", status)

        except Exception as error:
            print("ERROR:", error)

            records.append({
                "file": file,
                "provider": "UNKNOWN",
                "datetime": None,
                "status": "PROCESSING ERROR"
            })

    # Save inspection report
    import csv

    report_path = OUTPUT_DIR / "inspection_report.csv"
    OUTPUT_DIR.mkdir(exist_ok=True)

    with open(report_path, "w", newline="", encoding="utf-8") as csvfile:

        writer = csv.writer(csvfile)

        writer.writerow([
            "Filename",
            "Provider",
            "Travel Date",
            "Travel Time",
            "Status"
        ])

        for record in records:

            dt = record["datetime"]

            writer.writerow([
                record["file"].name,
                record["provider"],
                dt.strftime("%d-%m-%Y") if dt else "",
                dt.strftime("%I:%M %p") if dt else "",
                record["status"]
            ])

    print("\n" + "=" * 65)
    print("INSPECTION COMPLETED")
    print("Report saved:", report_path)
    print("=" * 65)


if __name__ == "__main__":
    inspect_bills()
