from database import export_to_csv, init_db

if __name__ == "__main__":
    init_db()
    output_filename = "products_export.csv"
    success, count = export_to_csv(output_filename)
    if success:
        print(f"✅ Successfully exported {count} products to '{output_filename}'.")
    else:
        print("⚠️ No products found in the database. Run scraper.py first!")

