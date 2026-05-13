import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "products.db"


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def init_db():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                price REAL NOT NULL,
                picture_href TEXT
            )
            """
        )
        connection.commit()


def save_to_db(items):
    init_db()

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM products")
        cursor.executemany(
            """
            INSERT INTO products (title, price, picture_href)
            VALUES (?, ?, ?)
            """,
            [
                (
                    item["Title"],
                    item["Price"],
                    item["Picture href"],
                )
                for item in items
            ],
        )
        connection.commit()


def get_products_above_price(min_price):
    init_db()

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT id, title, price, picture_href
            FROM products
            WHERE price > ?
            ORDER BY price ASC
            """,
            (min_price,),
        )
        rows = cursor.fetchall()

    return [
        {
            "id": row[0],
            "title": row[1],
            "price": row[2],
            "picture_href": row[3],
        }
        for row in rows
    ]
