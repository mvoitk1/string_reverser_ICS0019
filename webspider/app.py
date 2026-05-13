import os

from flask import Flask, jsonify, render_template, request

from database import get_products_above_price, init_db
from scraper import (
    DEFAULT_CATEGORY,
    DEFAULT_KEYWORD,
    DEFAULT_MIN_PAGES,
    DEFAULT_MIN_PRODUCTS,
    get_category_options,
    run_scraper,
)


app = Flask(__name__)


@app.route("/")
def index():
    init_db()
    return render_template(
        "index.html",
        category_options=get_category_options(),
        default_category=DEFAULT_CATEGORY,
        default_keyword=DEFAULT_KEYWORD,
        default_min_pages=DEFAULT_MIN_PAGES,
        default_min_products=DEFAULT_MIN_PRODUCTS,
    )


@app.route("/api/products")
def api_products():
    min_price_raw = request.args.get("min_price", "0").strip()

    try:
        min_price = float(min_price_raw or 0)
    except ValueError:
        return jsonify({"error": "min_price must be a number"}), 400

    return jsonify(get_products_above_price(min_price))


@app.route("/api/scrape", methods=["POST"])
def api_scrape():
    payload = request.get_json(silent=True) or {}
    category = (payload.get("category") or DEFAULT_CATEGORY).strip()
    keyword = (payload.get("keyword") or DEFAULT_KEYWORD).strip()

    try:
        min_pages = int(payload.get("min_pages", DEFAULT_MIN_PAGES))
        min_products = int(payload.get("min_products", DEFAULT_MIN_PRODUCTS))
    except (TypeError, ValueError):
        return jsonify({"error": "min_pages and min_products must be numbers"}), 400

    if min_pages < 1 or min_products < 1:
        return jsonify({"error": "min_pages and min_products must be greater than 0"}), 400

    try:
        items = run_scraper(
            category=category,
            min_pages=min_pages,
            min_products=min_products,
            keyword=keyword,
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        return jsonify({"error": str(error)}), 500

    return jsonify(
        {
            "message": "Scrape completed",
            "category": category,
            "keyword": keyword,
            "count": len(items),
        }
    )


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=False)
