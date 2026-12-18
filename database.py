
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
DB_DIR = ROOT / "data"
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "pricewise.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()

    connection.executescript("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        brand TEXT,
        category TEXT NOT NULL,
        subcategory TEXT,
        model TEXT,
        variant TEXT,
        color TEXT,
        description TEXT,
        image_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS offers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        platform TEXT NOT NULL,
        price REAL NOT NULL,
        original_price REAL,
        product_url TEXT,
        availability TEXT,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id)
    );

    CREATE TABLE IF NOT EXISTS price_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        offer_id INTEGER NOT NULL,
        price REAL NOT NULL,
        recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (offer_id) REFERENCES offers(id)
    );

    CREATE INDEX IF NOT EXISTS idx_products_category
    ON products(category);

    CREATE INDEX IF NOT EXISTS idx_products_brand
    ON products(brand);

    CREATE INDEX IF NOT EXISTS idx_offers_product
    ON offers(product_id);
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
    print("PriceWise database initialized successfully!")
