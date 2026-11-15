import sqlite3
import csv
from contextlib import contextmanager
from typing import List, Dict, Any, Optional, Tuple, Generator

DATABASE_FILE = "products.db"


@contextmanager
def get_db_cursor(db_file: str = DATABASE_FILE) -> Generator[sqlite3.Cursor, None, None]:
    """
    Context manager that yields a cursor and automatically handles commit and connection closing.
    Ensures file locks are always released on Windows.
    """
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        yield cursor
        conn.commit()
    finally:
        conn.close()


def init_db(db_file: str = DATABASE_FILE) -> None:
    """
    Initializes the database table with an appropriate schema and unique product URL identifier.
    """
    with get_db_cursor(db_file) as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                availability TEXT NOT NULL,
                product_url TEXT NOT NULL UNIQUE,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def insert_product(name: str, price: float, availability: str, product_url: str, db_file: str = DATABASE_FILE) -> bool:
    """
    Inserts a single product record into the database.
    Prevents duplicates by checking the unique product_url.
    Returns True if inserted, False if it was a duplicate or error.
    """
    try:
        with get_db_cursor(db_file) as cursor:
            cursor.execute("""
                INSERT INTO products (name, price, availability, product_url)
                VALUES (?, ?, ?, ?)
            """, (name, price, availability, product_url))
            return True
    except sqlite3.IntegrityError:
        # Duplicate product_url encountered
        return False
    except Exception as e:
        print(f"Database error on insert: {e}")
        return False


def insert_or_update_product(name: str, price: float, availability: str, product_url: str, db_file: str = DATABASE_FILE) -> str:
    """
    Inserts a product or updates its price & availability if already existing.
    Returns 'inserted', 'updated', or 'failed'.
    """
    try:
        with get_db_cursor(db_file) as cursor:
            cursor.execute("SELECT id FROM products WHERE product_url = ?", (product_url,))
            existing = cursor.fetchone()
            if existing:
                cursor.execute("""
                    UPDATE products
                    SET name = ?, price = ?, availability = ?
                    WHERE id = ?
                """, (name, price, availability, existing["id"]))
                return "updated"
            else:
                cursor.execute("""
                    INSERT INTO products (name, price, availability, product_url)
                    VALUES (?, ?, ?, ?)
                """, (name, price, availability, product_url))
                return "inserted"
    except Exception as e:
        print(f"Database error inserting/updating: {e}")
        return "failed"


def get_all_products(db_file: str = DATABASE_FILE) -> List[Dict[str, Any]]:
    """Retrieves all products from the database ordered by ID."""
    with get_db_cursor(db_file) as cursor:
        cursor.execute("SELECT * FROM products ORDER BY id ASC")
        return [dict(row) for row in cursor.fetchall()]


def get_product_by_id(product_id: int, db_file: str = DATABASE_FILE) -> Optional[Dict[str, Any]]:
    """Retrieves a single product by its unique database ID."""
    with get_db_cursor(db_file) as cursor:
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def update_product(product_id: int, name: str, price: float, availability: str, db_file: str = DATABASE_FILE) -> bool:
    """
    Updates an existing product record by its ID.
    Returns True if successfully updated, False if product was not found.
    """
    with get_db_cursor(db_file) as cursor:
        cursor.execute("""
            UPDATE products
            SET name = ?, price = ?, availability = ?
            WHERE id = ?
        """, (name, price, availability, product_id))
        return cursor.rowcount > 0


def delete_product(product_id: int, db_file: str = DATABASE_FILE) -> bool:
    """
    Deletes a product record by its ID.
    Returns True if successfully deleted, False if product was not found.
    """
    with get_db_cursor(db_file) as cursor:
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        return cursor.rowcount > 0


def search_and_filter(
    name_query: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    availability_filter: Optional[str] = None,
    db_file: str = DATABASE_FILE
) -> List[Dict[str, Any]]:
    """
    Searches products by name (case-insensitive substring) and filters by price range and availability.
    """
    query = "SELECT * FROM products WHERE 1=1"
    params: List[Any] = []

    if name_query:
        query += " AND LOWER(name) LIKE LOWER(?)"
        params.append(f"%{name_query.strip()}%")

    if min_price is not None:
        query += " AND price >= ?"
        params.append(min_price)

    if max_price is not None:
        query += " AND price <= ?"
        params.append(max_price)

    if availability_filter:
        query += " AND LOWER(availability) LIKE LOWER(?)"
        params.append(f"%{availability_filter.strip()}%")

    query += " ORDER BY price ASC"

    with get_db_cursor(db_file) as cursor:
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def get_price_extremes(db_file: str = DATABASE_FILE) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """
    Returns a tuple of (cheapest_product, most_expensive_product) using SQL.
    """
    with get_db_cursor(db_file) as cursor:
        # Cheapest
        cursor.execute("SELECT * FROM products ORDER BY price ASC LIMIT 1")
        cheapest = cursor.fetchone()
        
        # Most expensive
        cursor.execute("SELECT * FROM products ORDER BY price DESC LIMIT 1")
        expensive = cursor.fetchone()

        return (dict(cheapest) if cheapest else None, dict(expensive) if expensive else None)


def get_average_price(db_file: str = DATABASE_FILE) -> Optional[float]:
    """
    Calculates the average product price directly using SQL AVG().
    Returns the average float or None if database is empty.
    """
    with get_db_cursor(db_file) as cursor:
        cursor.execute("SELECT AVG(price) as avg_price FROM products")
        row = cursor.fetchone()
        if row and row["avg_price"] is not None:
            return round(row["avg_price"], 2)
        return None


def get_product_count(db_file: str = DATABASE_FILE) -> int:
    """Returns the total number of products in the database."""
    with get_db_cursor(db_file) as cursor:
        cursor.execute("SELECT COUNT(*) as total FROM products")
        row = cursor.fetchone()
        return row["total"] if row else 0


def export_to_csv(filename: str = "products_export.csv", db_file: str = DATABASE_FILE) -> Tuple[bool, int]:
    """
    Exports all products from SQLite to a clean CSV file.
    Returns (True, count) on success, or (False, 0) on failure.
    """
    products = get_all_products(db_file)
    if not products:
        return False, 0

    fieldnames = ["id", "name", "price", "availability", "product_url", "scraped_at"]
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(products)

    return True, len(products)
