import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify
from database import (
    init_db,
    get_all_products,
    get_product_by_id,
    insert_product,
    update_product,
    delete_product,
    search_and_filter,
    get_price_extremes,
    get_average_price,
    get_product_count,
    export_to_csv,
    DATABASE_FILE
)
from scraper import scrape_books

app = Flask(__name__)
app.secret_key = "market_research_tool_secret_key"


@app.before_request
def setup_database_if_needed():
    """Ensure database exists before handling requests."""
    init_db()


@app.route("/", methods=["GET"])
def index():
    """Main dashboard page: displays products, filters, and SQL statistics."""
    query = request.args.get("q", "").strip()
    min_price_raw = request.args.get("min_price", "").strip()
    max_price_raw = request.args.get("max_price", "").strip()
    availability = request.args.get("availability", "").strip()

    min_price = float(min_price_raw) if min_price_raw else None
    max_price = float(max_price_raw) if max_price_raw else None

    # Retrieve products (filtered or all)
    if query or min_price is not None or max_price is not None or availability:
        products = search_and_filter(
            name_query=query if query else None,
            min_price=min_price,
            max_price=max_price,
            availability_filter=availability if availability else None
        )
    else:
        products = get_all_products()

    # Calculate SQL statistics
    total_count = get_product_count()
    avg_price = get_average_price()
    cheapest, most_expensive = get_price_extremes()

    return render_template(
        "index.html",
        products=products,
        total_count=total_count,
        avg_price=avg_price,
        cheapest=cheapest,
        most_expensive=most_expensive
    )


@app.route("/scrape", methods=["POST"])
def trigger_scrape():
    """Triggers the web scraper to fetch products and save them into SQLite."""
    try:
        target_count = int(request.form.get("target_count", 40))
    except ValueError:
        target_count = 40

    result = scrape_books(target_count=target_count, delay_seconds=1.0)
    flash(
        f"Scraping completed in {result['elapsed_seconds']}s! "
        f"Scraped {result['total_scraped']} products: {result['newly_inserted']} newly added, {result['updated']} updated.",
        "success"
    )
    return redirect(url_for("index"))


@app.route("/product/add", methods=["POST"])
def add_product_route():
    """Manually add a product."""
    name = request.form.get("name", "").strip()
    price_raw = request.form.get("price", "").strip()
    availability = request.form.get("availability", "In stock").strip()
    product_url = request.form.get("product_url", "").strip()

    if not name or not price_raw or not product_url:
        flash("All fields are required to add a product.", "error")
        return redirect(url_for("index"))

    try:
        price = float(price_raw)
    except ValueError:
        flash("Invalid price value.", "error")
        return redirect(url_for("index"))

    success = insert_product(name, price, availability, product_url)
    if success:
        flash(f"Product '{name}' added successfully!", "success")
    else:
        flash(f"Could not add product: A product with this URL already exists.", "error")

    return redirect(url_for("index"))


@app.route("/product/edit/<int:product_id>", methods=["POST"])
def edit_product_route(product_id: int):
    """Updates an existing product."""
    name = request.form.get("name", "").strip()
    price_raw = request.form.get("price", "").strip()
    availability = request.form.get("availability", "In stock").strip()

    try:
        price = float(price_raw)
    except ValueError:
        flash("Invalid price value.", "error")
        return redirect(url_for("index"))

    success = update_product(product_id, name, price, availability)
    if success:
        flash(f"Product #{product_id} updated successfully!", "success")
    else:
        flash(f"Product #{product_id} not found.", "error")

    return redirect(url_for("index"))


@app.route("/product/delete/<int:product_id>", methods=["POST"])
def delete_product_route(product_id: int):
    """Deletes a product by ID."""
    success = delete_product(product_id)
    if success:
        flash(f"Product #{product_id} deleted successfully.", "success")
    else:
        flash(f"Product #{product_id} could not be deleted.", "error")

    return redirect(url_for("index"))


@app.route("/export", methods=["GET"])
def export_csv_route():
    """Exports SQLite products to CSV and triggers a file download."""
    csv_file = "products_export.csv"
    success, count = export_to_csv(csv_file)
    if not success:
        flash("No products available to export.", "warning")
        return redirect(url_for("index"))

    return send_file(csv_file, as_attachment=True, download_name="books_market_research.csv")


@app.route("/api/stats", methods=["GET"])
def api_stats():
    """Returns market research statistics as JSON."""
    total_count = get_product_count()
    avg_price = get_average_price()
    cheapest, most_expensive = get_price_extremes()

    return jsonify({
        "total_products": total_count,
        "average_price": avg_price,
        "cheapest_product": cheapest,
        "most_expensive_product": most_expensive
    })


if __name__ == "__main__":
    init_db()
    print("🚀 Starting Product Market Research Tool on http://127.0.0.1:5000 ...")
    app.run(debug=True, port=5000)

