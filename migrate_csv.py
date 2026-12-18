
import csv
import sqlite3
from database import initialize_database
from pathlib import Path

ROOT = Path(__file__).parent
CSV_FILE = ROOT / "data" / "products.csv"
DB_FILE = ROOT / "data" / "pricewise.db"


def migrate_products():
    if not CSV_FILE.exists():
        raise FileNotFoundError("data/products.csv was not found.")

    initialize_database()
    connection = sqlite3.connect(DB_FILE)
    connection.execute("PRAGMA foreign_keys = ON")

    migrated = 0
    skipped = 0

    with CSV_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "product", "category", "platform",
            "price", "product_url", "availability"
        }

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError(
                "CSV columns do not match the required format."
            )

        for row in reader:
            name = row["product"].strip()
            category = row["category"].strip()
            platform = row["platform"].strip()

            if not name or not category or not platform:
                skipped += 1
                continue

            try:
                price = float(
                    row["price"].strip().replace(",", "").replace("₹", "")
                )
            except (ValueError, AttributeError):
                skipped += 1
                continue

            product = connection.execute(
                """
                SELECT id FROM products
                WHERE name = ? AND category = ?
                """,
                (name, category)
            ).fetchone()

            if product:
                product_id = product[0]
            else:
                cursor = connection.execute(
                    """
                    INSERT INTO products (name, category)
                    VALUES (?, ?)
                    """,
                    (name, category)
                )
                product_id = cursor.lastrowid

            product_url = row["product_url"].strip()
            availability = row["availability"].strip()

            existing_offer = connection.execute(
                """
                SELECT id FROM offers
                WHERE product_id = ?
                  AND platform = ?
                  AND product_url = ?
                """,
                (product_id, platform, product_url)
            ).fetchone()

            if existing_offer:
                skipped += 1
                continue

            cursor = connection.execute(
                """
                INSERT INTO offers (
                    product_id, platform, price,
                    product_url, availability
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    product_id,
                    platform,
                    price,
                    product_url,
                    availability
                )
            )

            connection.execute(
                """
                INSERT INTO price_history (offer_id, price)
                VALUES (?, ?)
                """,
                (cursor.lastrowid, price)
            )

            migrated += 1

    connection.commit()
    connection.close()

    print(f"Migration complete. Offers added: {migrated}")
    print(f"Rows skipped: {skipped}")


if __name__ == "__main__":
    migrate_products()
