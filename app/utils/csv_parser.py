import csv
import io
from datetime import datetime
from typing import Tuple
from app.models.expense import CategoryEnum

VALID_CATEGORIES = {c.value for c in CategoryEnum}


def parse_csv_content(content: bytes) -> Tuple[list, list]:
    """
    Parse CSV bytes into a list of expense dicts.

    Expected CSV columns (case-insensitive):
        title, amount, category, description, date

    Returns:
        (records, errors) — records ready for MongoDB insert, errors list
    """
    records = []
    errors = []

    try:
        text = content.decode("utf-8-sig")  # handle BOM
        reader = csv.DictReader(io.StringIO(text))

        # Normalize headers to lowercase
        if reader.fieldnames is None:
            return [], ["CSV file is empty or has no headers"]

        reader.fieldnames = [h.strip().lower() for h in reader.fieldnames]

        if "title" not in reader.fieldnames or "amount" not in reader.fieldnames:
            return [], ["CSV must have at least 'title' and 'amount' columns"]

        for i, row in enumerate(reader, start=2):  # row 1 = header
            row_errors = []

            # --- title ---
            title = row.get("title", "").strip()
            if not title:
                row_errors.append("title is required")

            # --- amount ---
            try:
                amount = float(row.get("amount", "").strip())
                if amount <= 0:
                    row_errors.append("amount must be positive")
            except (ValueError, AttributeError):
                amount = None
                row_errors.append("amount must be a valid number")

            # --- category ---
            raw_cat = row.get("category", "").strip()
            # Try to match case-insensitively
            category = "Other"
            if raw_cat:
                matched = next(
                    (c for c in VALID_CATEGORIES if c.lower() == raw_cat.lower()), None
                )
                category = matched if matched else "Other"

            # --- description ---
            description = row.get("description", "").strip() or None

            # --- date ---
            raw_date = row.get("date", "").strip()
            date = datetime.utcnow()
            if raw_date:
                for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
                    try:
                        date = datetime.strptime(raw_date, fmt)
                        break
                    except ValueError:
                        continue

            if row_errors:
                errors.append(f"Row {i}: {'; '.join(row_errors)}")
                continue

            records.append(
                {
                    "title": title,
                    "amount": amount,
                    "category": category,
                    "description": description,
                    "date": date,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                }
            )

    except Exception as e:
        errors.append(f"Failed to parse CSV: {str(e)}")

    return records, errors
