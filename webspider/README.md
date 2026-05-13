# Euronics Web Scraper

This project scrapes product listings from `euronics.ee`, stores the data in JSON and SQLite, and exposes the saved results through a small Flask app.

## Project files

- `scraper.py` - recursively scrapes listings and saves them to `products.json` and `products.db`
- `database.py` - SQLite setup and query helpers
- `app.py` - Flask web app and API
- `templates/index.html` - simple frontend for filtering results by minimum price

## Features

- Recursive page scraping with `scrape_page(url, page_number, all_items=[])`
- Extracts:
  - `Title`
  - `Price`
  - `Picture href`
- Saves JSON in this format:

```json
{
  "Title": "Example product",
  "Price": 199.99,
  "Picture href": "https://example.com/image.jpg"
}
```

- Stores data in SQLite table `products`
- API endpoint for filtering products above a price threshold

## Requirements

- Python 3.10+
- Recommended packages:
  - `flask`
  - `requests`
  - `beautifulsoup4`

Install them in the project virtual environment:

```bash
.venv/bin/pip install flask requests beautifulsoup4
```

## Run the scraper

```bash
.venv/bin/python scraper.py
```

When the scraper succeeds, it will:

1. Scrape products from `euronics.ee`
2. Save them to `products.json`
3. Clear old rows in `products.db`
4. Insert the fresh results into SQLite

## Run the Flask app

```bash
.venv/bin/python app.py
```

The app runs on:

```text
http://127.0.0.1:5000
```

## API

Filter products by minimum price:

```text
GET /api/products?min_price=200
```

Example response:

```json
[
  {
    "id": 1,
    "title": "Example product",
    "price": 250.0,
    "picture_href": "https://example.com/image.jpg"
  }
]
```

## Database schema

Database file:

```text
products.db
```

Table:

```sql
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    price REAL NOT NULL,
    picture_href TEXT
);
```

## Notes about euronics.ee

The scraper targets the `Kodumasinad` category on `euronics.ee` and follows the site's "load more products" continuation token recursively. The parser extracts visible product cards only, de-duplicates by product URL, and stops after at least 5 recursive page loads or 150 products, unless the site has no more results sooner.

## Current project state

- Code structure is complete
- SQLite integration is working
- Flask API is working
- Frontend page is working
- Live scraping works against `euronics.ee` with plain `requests`
