# 🛍️ Product Market Research Tool

A beginner-friendly Python tool for online shop owners to collect product information from the web, save it into a database, and analyze prices.

---

## 🎯 Target Source

- **Website:** [Books to Scrape](http://books.toscrape.com/)
- **Permission:** This website is an open practice sandbox specifically built for learning and practicing web scraping safely and legally.
- **Data Extracted:**
  - Product Name
  - Product Price (in £)
  - Stock Availability (e.g., "In stock")
  - Product URL (unique link to the item)

---

## ✨ Features

1. **Automated Web Scraping:** Scrapes 40+ product records from Books to Scrape with respectful rate limiting (1-second delay between requests).
2. **Duplicate Prevention:** Uses the unique product URL so identical products are never saved twice.
3. **SQLite Database Storage:** Automatically creates a database table (`products.db`) with an auto-incrementing ID and unique constraints.
4. **Full CRUD Operations:** You can Create (insert), Read (view), Update (edit), and Delete records anytime.
5. **Search & Filter:** Search products by name keyword, filter by minimum/maximum price, or filter by stock status.
6. **SQL-Powered Statistics:**
   - Calculates the **Average Product Price** using SQL `AVG()`.
   - Finds the **Cheapest Product** and **Most Expensive Product** using SQL `MIN()` and `MAX()`.
7. **Bonus - CSV Export:** Export all product records into an Excel-compatible `products_export.csv` file.
8. **Bonus - Web Dashboard (Flask):** A clean, modern web interface with search bars, stat cards, and edit/delete buttons.

---

## 📋 Requirements & Dependencies

Make sure you have **Python 3.8 or newer** installed on your computer.

The project uses three popular Python libraries:
- `requests`: To download web pages from the internet.
- `beautifulsoup4`: To read and extract product details from HTML.
- `flask`: To run the web dashboard.

---

## 🚀 Easy Step-by-Step Installation

### Step 1: Clone or Download the Project
Open your terminal or command prompt and run:
```bash
git clone https://github.com/syedsaeedalsefat-max/Project-04.git
cd Project-04
```

### Step 2: Install Required Libraries
Run this single command:
```bash
pip install -r requirements.txt
```

---

## 🎮 How to Run

You have two easy ways to use this tool:

### Method 1: Interactive Terminal Menu (Recommended for CLI)
Run:
```bash
python main.py
```
You will see a simple numbered menu:
```text
=======================================================
   🛍️  PRODUCT MARKET RESEARCH TOOL (SQLite + Scraper)
=======================================================
 1. 🌐 Scrape Books from Web (Books to Scrape)
 2. 📋 View All Products in Database
 3. 🔍 Search & Filter Products
 4. 📊 View Price Statistics (Average, Cheapest, Most Expensive)
 5. ➕ Add a Product Manually
 6. ✏️ Update a Product
 7. ❌ Delete a Product
 8. 💾 Export Products to CSV File
 9. 🚀 Launch Flask Web Dashboard
 0. 🚪 Exit
=======================================================
```
Simply type a number (0–9) and press **Enter**!

---

### Method 2: Beautiful Web Dashboard (Flask)
Run:
```bash
python app.py
```
Then open your web browser (Chrome, Edge, Firefox, etc.) and go to:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

From this web page, you can:
- View summary statistics cards (Total Books, Average Price, Cheapest Book, Most Expensive Book).
- Search books by title and filter by price range with live results.
- Click **"Scrape Now"** to fetch fresh books directly from the web.
- Click **"Add Product"** to insert a custom item.
- Click **"Export CSV"** to download the spreadsheet to your computer.
- Click the edit or delete buttons on any row to manage records.

---

## 🛠️ Other Handy Commands

- **Run the Scraper Directly:**
  ```bash
  python scraper.py
  ```
- **Export Database to CSV Directly:**
  ```bash
  python export_csv.py
  ```
- **Run the Automated Tests:**
  ```bash
  python test_project.py
  ```

---

## 📁 Project File Structure

```text
Project 4/
├── database.py         # SQLite database setup, CRUD queries, search & price stats
├── scraper.py          # Web scraper with rate-limiting & duplicate checks
├── app.py              # Flask web dashboard server
├── main.py             # User-friendly interactive terminal menu
├── export_csv.py       # Helper script to export database records to CSV
├── test_project.py     # Automated test suite
├── requirements.txt    # List of required Python packages
├── .gitignore          # Files to ignore in git version control
├── products.db         # SQLite database file storing product records
├── products_export.csv # Exported CSV file
├── templates/
│   └── index.html      # Modern Bootstrap 5 web interface
└── README.md           # Easy English guide and documentation
```

---

## ⚖️ Ethics & Permissions Notice
This project exclusively scrapes **Books to Scrape** (`http://books.toscrape.com/`), which is specifically designed and hosted for web scraping practice. The scraper includes a polite `User-Agent` header, respects rate limits with intentional pauses between requests, and does not bypass access controls or overload the server.

