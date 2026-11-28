import sys
import subprocess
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


def print_header(title: str):
    print("\n" + "=" * 65)
    print(f"   {title}")
    print("=" * 65)


def display_products_table(products):
    if not products:
        print("\n[!] No products found.")
        return

    print("\n" + "-" * 85)
    print(f"{'ID':<5} | {'Product Name':<42} | {'Price':<10} | {'Status':<12} | {'URL'}")
    print("-" * 85)
    for p in products:
        name = p['name'][:40] + ".." if len(p['name']) > 40 else p['name']
        print(f"{p['id']:<5} | {name:<42} | £{p['price']:<9.2f} | {p['availability']:<12} | {p['product_url'][:40]}...")
    print("-" * 85)
    print(f"Total shown: {len(products)} record(s)\n")


def menu_scrape():
    print_header("🌐 WEB SCRAPER (Books to Scrape)")
    print("Target source: http://books.toscrape.com/ (Permitted practice website)")
    try:
        count_input = input("Enter number of products to scrape (default 40, min 30): ").strip()
        count = int(count_input) if count_input else 40
    except ValueError:
        count = 40

    scrape_books(target_count=count, delay_seconds=1.0)


def menu_view_all():
    print_header("📋 ALL STORED PRODUCTS")
    products = get_all_products()
    display_products_table(products)


def menu_search_and_filter():
    print_header("🔍 SEARCH AND FILTER PRODUCTS")
    name_q = input("Search by product name (or press Enter to skip): ").strip()
    
    min_p_str = input("Minimum price (£) (or press Enter to skip): ").strip()
    max_p_str = input("Maximum price (£) (or press Enter to skip): ").strip()
    avail_str = input("Availability (e.g. In stock / Out of stock / press Enter to skip): ").strip()

    min_p = float(min_p_str) if min_p_str else None
    max_p = float(max_p_str) if max_p_str else None
    avail = avail_str if avail_str else None

    results = search_and_filter(
        name_query=name_q if name_q else None,
        min_price=min_p,
        max_price=max_p,
        availability_filter=avail
    )
    display_products_table(results)


def menu_stats():
    print_header("📊 PRODUCT PRICE & MARKET STATISTICS (SQL Powered)")
    total = get_product_count()
    if total == 0:
        print("\n[!] Database is empty. Please run scraping first (Option 1).")
        return

    avg_price = get_average_price()
    cheapest, most_expensive = get_price_extremes()

    print(f"📦 Total Products in Database:  {total}")
    print(f"📈 Average Product Price (SQL): £{avg_price:.2f}" if avg_price is not None else "📈 Average Price: N/A")
    
    if cheapest:
        print(f"\n🟢 CHEAPEST PRODUCT:")
        print(f"   - Name:  {cheapest['name']}")
        print(f"   - Price: £{cheapest['price']:.2f}")
        print(f"   - URL:   {cheapest['product_url']}")
    
    if most_expensive:
        print(f"\n🔴 MOST EXPENSIVE PRODUCT:")
        print(f"   - Name:  {most_expensive['name']}")
        print(f"   - Price: £{most_expensive['price']:.2f}")
        print(f"   - URL:   {most_expensive['product_url']}")
    print("=" * 65)


def menu_add_product():
    print_header("➕ ADD NEW PRODUCT (MANUAL INSERT)")
    name = input("Enter product name: ").strip()
    if not name:
        print("[!] Product name cannot be empty.")
        return

    try:
        price = float(input("Enter product price (£): ").strip())
    except ValueError:
        print("[!] Invalid price format.")
        return

    availability = input("Enter availability (default: In stock): ").strip() or "In stock"
    url = input("Enter unique product URL: ").strip()
    if not url:
        print("[!] Product URL is required as unique identifier.")
        return

    success = insert_product(name, price, availability, url)
    if success:
        print(f"[✓] Product '{name}' inserted successfully!")
    else:
        print("[!] Failed to insert: A product with this URL already exists.")


def menu_update_product():
    print_header("✏️ UPDATE PRODUCT RECORD")
    try:
        pid = int(input("Enter Product ID to update: ").strip())
    except ValueError:
        print("[!] Invalid ID.")
        return

    existing = get_product_by_id(pid)
    if not existing:
        print(f"[!] Product with ID {pid} not found.")
        return

    print(f"\nCurrent Details:")
    print(f"Name:         {existing['name']}")
    print(f"Price:        £{existing['price']:.2f}")
    print(f"Availability: {existing['availability']}")
    print("-" * 40)

    name = input(f"New name (press Enter to keep '{existing['name']}'): ").strip() or existing['name']
    price_str = input(f"New price (press Enter to keep £{existing['price']:.2f}): ").strip()
    price = float(price_str) if price_str else existing['price']
    avail = input(f"New availability (press Enter to keep '{existing['availability']}'): ").strip() or existing['availability']

    if update_product(pid, name, price, avail):
        print(f"[✓] Product #{pid} updated successfully!")
    else:
        print("[!] Update failed.")


def menu_delete_product():
    print_header("❌ DELETE PRODUCT RECORD")
    try:
        pid = int(input("Enter Product ID to delete: ").strip())
    except ValueError:
        print("[!] Invalid ID.")
        return

    existing = get_product_by_id(pid)
    if not existing:
        print(f"[!] Product with ID {pid} not found.")
        return

    confirm = input(f"Are you sure you want to delete '{existing['name']}'? (y/N): ").strip().lower()
    if confirm == 'y':
        if delete_product(pid):
            print(f"[✓] Product #{pid} deleted successfully.")
        else:
            print("[!] Could not delete product.")
    else:
        print("[*] Deletion cancelled.")


def menu_export_csv():
    print_header("💾 EXPORT PRODUCTS TO CSV")
    filename = input("Enter export file name (default: products_export.csv): ").strip() or "products_export.csv"
    success, count = export_to_csv(filename)
    if success:
        print(f"[✓] Successfully exported {count} products to '{filename}'!")
    else:
        print("[!] No products found to export. Please scrape first.")


def menu_launch_web():
    print_header("🚀 LAUNCH FLASK WEB DASHBOARD")
    print("Starting Flask web server on http://127.0.0.1:5000 ...")
    print("Press Ctrl+C in terminal when you want to stop the server.\n")
    try:
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n[*] Web server stopped.")


def main_menu():
    init_db()
    while True:
        print("\n" + "=" * 55)
        print("   🛍️  PRODUCT MARKET RESEARCH TOOL (SQLite + Scraper)")
        print("=" * 55)
        print(" 1. 🌐 Scrape Books from Web (Books to Scrape)")
        print(" 2. 📋 View All Products in Database")
        print(" 3. 🔍 Search & Filter Products")
        print(" 4. 📊 View Price Statistics (Average, Cheapest, Most Expensive)")
        print(" 5. ➕ Add a Product Manually")
        print(" 6. ✏️ Update a Product")
        print(" 7. ❌ Delete a Product")
        print(" 8. 💾 Export Products to CSV File")
        print(" 9. 🚀 Launch Flask Web Dashboard")
        print(" 0. 🚪 Exit")
        print("=" * 55)

        choice = input("Enter your choice (0-9): ").strip()

        if choice == "1":
            menu_scrape()
        elif choice == "2":
            menu_view_all()
        elif choice == "3":
            menu_search_and_filter()
        elif choice == "4":
            menu_stats()
        elif choice == "5":
            menu_add_product()
        elif choice == "6":
            menu_update_product()
        elif choice == "7":
            menu_delete_product()
        elif choice == "8":
            menu_export_csv()
        elif choice == "9":
            menu_launch_web()
        elif choice == "0":
            print("\nGoodbye! Have a great day! 👋\n")
            break
        else:
            print("[!] Invalid option. Please select 0 to 9.")


if __name__ == "__main__":
    main_menu()

