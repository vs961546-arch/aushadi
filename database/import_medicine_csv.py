import argparse
import csv
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from database import db


strength_re = re.compile(
    r"\b\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?\s*(?:mg|mcg|g|ml|IU)\b",
    re.IGNORECASE,
)


def clean(value):
    return str(value or "").strip() or None


def extract_strength(product_name, composition):
    for text in (product_name, composition):
        match = strength_re.search(str(text or ""))
        if match:
            return match.group(0).replace(" ", "")
    return None


def infer_dosage_form(product_name):
    text = str(product_name or "").lower()
    for label, marker in (
        ("Injection", "injection"),
        ("Tablet", "tablet"),
        ("Capsule", "capsule"),
        ("Syrup", "syrup"),
        ("Suspension", "suspension"),
        ("Cream", "cream"),
        ("Ointment", "ointment"),
        ("Gel", "gel"),
        ("Drops", "drop"),
        ("Inhaler", "inhaler"),
        ("Powder", "powder"),
    ):
        if marker in text:
            return label
    return None


def truncate(value, limit):
    value = clean(value)
    return value[:limit] if value else None


def parse_price(value):
    if not value:
        return None
    cleaned = re.sub(r"[^\d.]", "", str(value))
    try:
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def map_row(row):
    product_name = clean(row.get("product_name"))
    composition = clean(row.get("salt_composition"))
    if not product_name:
        return None
    strength = extract_strength(product_name, composition)
    source_reference = "Imported from medicine_data.csv; verify against the original dataset and manufacturer record"
    return (
        product_name,
        truncate(composition, 255),
        truncate(composition, 4000),
        truncate(strength, 100),
        infer_dosage_form(product_name),
        truncate(row.get("product_manufactured"), 255),
        parse_price(row.get("product_price")),
        truncate(row.get("medicine_desc"), 4000),
        truncate(row.get("side_effects"), 4000),
        truncate(row.get("drug_interactions"), 4000),
        source_reference,
    )


def import_csv(csv_path, batch_size=500):
    insert_sql = """INSERT INTO medicines
        (brand_name, generic_name, composition, strength, dosage_form,
         manufacturer, price, uses, warnings, precautions, source_reference)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
    connection = db.get_connection()
    cursor = connection.cursor()
    imported = skipped = 0
    batch = []
    try:
        with Path(csv_path).open("r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            required = {
                "product_name", "salt_composition", "product_manufactured",
                "medicine_desc", "side_effects", "drug_interactions",
            }
            if not required.issubset(reader.fieldnames or []):
                missing = sorted(required - set(reader.fieldnames or []))
                raise ValueError("Missing required CSV columns: " + ", ".join(missing))

            for row in reader:
                values = map_row(row)
                if values is None:
                    skipped += 1
                    continue
                batch.append(values)
                if len(batch) >= batch_size:
                    cursor.executemany(insert_sql, batch)
                    connection.commit()
                    imported += len(batch)
                    batch.clear()
                    print(f"Imported {imported:,} records...", file=sys.stderr)

            if batch:
                cursor.executemany(insert_sql, batch)
                connection.commit()
                imported += len(batch)
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()
    return imported, skipped


def main():
    parser = argparse.ArgumentParser(description="Import medicine CSV into MySQL")
    parser.add_argument("csv_path")
    parser.add_argument("--batch-size", type=int, default=500)
    args = parser.parse_args()
    imported, skipped = import_csv(args.csv_path, args.batch_size)
    print(f"Import complete: {imported:,} inserted, {skipped:,} skipped.")


if __name__ == "__main__":
    main()
