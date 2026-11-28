import os
import unittest
import database

TEST_DB = "test_products.db"


class TestProductResearchTool(unittest.TestCase):
    def setUp(self):
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)
        database.init_db(TEST_DB)

    def tearDown(self):
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

    def test_insert_and_retrieve(self):
        # Test insert
        ok = database.insert_product("Python Mastery", 25.50, "In stock", "http://example.com/p1", TEST_DB)
        self.assertTrue(ok)
        
        # Test retrieve
        products = database.get_all_products(TEST_DB)
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["name"], "Python Mastery")
        self.assertEqual(products[0]["price"], 25.50)

    def test_duplicate_prevention(self):
        # Insert first time
        database.insert_product("Book 1", 10.00, "In stock", "http://example.com/unique-url", TEST_DB)
        # Try inserting duplicate URL
        ok = database.insert_product("Book 1 Duplicate", 12.00, "In stock", "http://example.com/unique-url", TEST_DB)
        self.assertFalse(ok)

        # Count should still be 1
        self.assertEqual(database.get_product_count(TEST_DB), 1)

    def test_update_and_delete(self):
        database.insert_product("Old Title", 15.00, "In stock", "http://example.com/p2", TEST_DB)
        product = database.get_all_products(TEST_DB)[0]
        
        # Update
        updated = database.update_product(product["id"], "New Title", 19.99, "Out of stock", TEST_DB)
        self.assertTrue(updated)

        refetched = database.get_product_by_id(product["id"], TEST_DB)
        self.assertEqual(refetched["name"], "New Title")
        self.assertEqual(refetched["price"], 19.99)
        self.assertEqual(refetched["availability"], "Out of stock")

        # Delete
        deleted = database.delete_product(product["id"], TEST_DB)
        self.assertTrue(deleted)
        self.assertEqual(database.get_product_count(TEST_DB), 0)

    def test_search_and_filter(self):
        database.insert_product("Python Basics", 10.00, "In stock", "http://example.com/1", TEST_DB)
        database.insert_product("Advanced Python", 30.00, "In stock", "http://example.com/2", TEST_DB)
        database.insert_product("Data Science", 50.00, "In stock", "http://example.com/3", TEST_DB)

        # Search by name
        res = database.search_and_filter(name_query="Python", db_file=TEST_DB)
        self.assertEqual(len(res), 2)

        # Filter by price range
        res = database.search_and_filter(min_price=15.00, max_price=40.00, db_file=TEST_DB)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["name"], "Advanced Python")

    def test_extremes_and_average(self):
        database.insert_product("Cheap Book", 10.00, "In stock", "http://example.com/cheap", TEST_DB)
        database.insert_product("Mid Book", 20.00, "In stock", "http://example.com/mid", TEST_DB)
        database.insert_product("Expensive Book", 60.00, "In stock", "http://example.com/exp", TEST_DB)

        cheapest, most_expensive = database.get_price_extremes(TEST_DB)
        self.assertEqual(cheapest["price"], 10.00)
        self.assertEqual(most_expensive["price"], 60.00)

        avg_price = database.get_average_price(TEST_DB)
        # (10 + 20 + 60) / 3 = 30.0
        self.assertEqual(avg_price, 30.0)

    def test_export_csv(self):
        database.insert_product("Export Book", 14.50, "In stock", "http://example.com/exp-csv", TEST_DB)
        csv_file = "test_export.csv"
        ok, count = database.export_to_csv(csv_file, TEST_DB)
        self.assertTrue(ok)
        self.assertEqual(count, 1)
        self.assertTrue(os.path.exists(csv_file))
        if os.path.exists(csv_file):
            os.remove(csv_file)


if __name__ == "__main__":
    unittest.main()

