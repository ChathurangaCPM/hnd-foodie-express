"""
FoodieExpress Order Management System
Module: test_system.py
Description: Automated unit test suite verifying all algorithms, paradigms,
             database transactions, and business logic calculations.

Author: Junior Software Developer (QuickBite Solutions)
Unit: Pearson BTEC HND Unit 1: Programming (LO3, LO4, Activity 4.1 & 4.2)
"""

import unittest
import os
import tempfile
import sqlite3

from algorithms import generate_order_growth, calculate_bulk_cost
import procedural_engine as pe
from models import Order, RegularOrder, PremiumOrder, VIPOrder, Customer, create_order
from database import DatabaseManager


class TestFoodieExpressAlgorithms(unittest.TestCase):
    """Tests for Algorithm 1 and Algorithm 2 from Assignment Activity 1."""

    def test_algorithm_1_assignment_sample(self):
        """Test Algorithm 1 with sample from doc: 5, 8, 6 days -> [5, 8, 13, 21, 34, 55]."""
        result = generate_order_growth(5, 8, 6)
        self.assertEqual(result, [5, 8, 13, 21, 34, 55])

    def test_algorithm_1_base_cases(self):
        """Test Algorithm 1 with 1 and 2 days."""
        self.assertEqual(generate_order_growth(10, 20, 1), [10])
        self.assertEqual(generate_order_growth(10, 20, 2), [10, 20])

    def test_algorithm_1_invalid_inputs(self):
        """Test Algorithm 1 raises ValueError on invalid inputs."""
        with self.assertRaises(ValueError):
            generate_order_growth(-1, 5, 5)
        with self.assertRaises(ValueError):
            generate_order_growth(5, 5, 0)

    def test_algorithm_2_assignment_sample(self):
        """Test Algorithm 2 with sample from doc: Base=100.0, 4 items -> Rs. 50.40."""
        result = calculate_bulk_cost(100.0, 4)
        # 100 * 0.9 * 0.8 * 0.7 = 50.40
        self.assertEqual(result, 50.40)

    def test_algorithm_2_single_item(self):
        """Test Algorithm 2 with 1 item returns base price."""
        self.assertEqual(calculate_bulk_cost(250.0, 1), 250.00)

    def test_algorithm_2_invalid_inputs(self):
        """Test Algorithm 2 raises ValueError on invalid inputs."""
        with self.assertRaises(ValueError):
            calculate_bulk_cost(0, 5)
        with self.assertRaises(ValueError):
            calculate_bulk_cost(100, 0)


class TestProceduralEngine(unittest.TestCase):
    """Tests for Procedural Programming Paradigm (Code 2)."""

    def test_assignment_sample_calculation(self):
        """
        Verify: 3 items @ Rs. 500, 4 km distance, Premium tier (10% off)
        Food = 1500, Delivery = 200, Discount = 150, Total = 1550.00
        """
        food = pe.food_cost(3, 500.0)
        self.assertEqual(food, 1500.0)

        fee = pe.delivery_fee(4.0, food)
        self.assertEqual(fee, 200.0)

        disc = pe.discount("Premium", food)
        self.assertEqual(disc, 150.0)

        total = pe.total_payable(3, 500.0, 4.0, "Premium")
        self.assertEqual(total, 1550.0)

    def test_free_delivery_threshold(self):
        """Orders with food subtotal > Rs. 5,000 should have Rs. 0 delivery fee."""
        food = pe.food_cost(6, 1000.0)  # 6000.0 > 5000.0
        fee = pe.delivery_fee(10.0, food)
        self.assertEqual(fee, 0.0)

    def test_max_distance_validation(self):
        """Distances above 20 km must raise ValueError."""
        with self.assertRaises(ValueError):
            pe.delivery_fee(20.5, 1000.0)


class TestObjectOrientedModels(unittest.TestCase):
    """Tests for Object-Oriented Paradigm (Code 3 & Class Hierarchy)."""

    def test_order_oop_encapsulation_and_calculations(self):
        order = Order("Nimal", "Premium", 3, 500.0, 4.0)
        self.assertEqual(order.customer, "Nimal")
        self.assertEqual(order.food_cost(), 1500.0)
        self.assertEqual(order.delivery_fee(), 200.0)
        self.assertEqual(order.discount(), 150.0)
        self.assertEqual(order.total_payable(), 1550.0)
        self.assertFalse(order.is_free_delivery())

    def test_order_polymorphism_subclasses(self):
        reg = create_order("Alice", "Regular", 2, 500.0, 3.0)
        prem = create_order("Bob", "Premium", 2, 500.0, 3.0)
        vip = create_order("Charlie", "VIP", 2, 500.0, 3.0)

        self.assertIsInstance(reg, RegularOrder)
        self.assertIsInstance(prem, PremiumOrder)
        self.assertIsInstance(vip, VIPOrder)

        # Reg: 1000 + 150 - 0 = 1150.00
        self.assertEqual(reg.total_payable(), 1150.00)
        # Prem: 1000 + 150 - 100 = 1050.00
        self.assertEqual(prem.total_payable(), 1050.00)
        # VIP: 1000 + 150 - 200 = 950.00
        self.assertEqual(vip.total_payable(), 950.00)

    def test_free_delivery_threshold_oop(self):
        vip_large = VIPOrder("David", 10, 600.0, 15.0)  # Food = 6000
        self.assertTrue(vip_large.is_free_delivery())
        self.assertEqual(vip_large.delivery_fee(), 0.0)
        # Food: 6000, Del: 0, Disc (20%): 1200 -> Total: 4800.00
        self.assertEqual(vip_large.total_payable(), 4800.00)


class TestRelationalDatabase(unittest.TestCase):
    """Tests for SQLite Relational Database Management (Activity 3.2 & 4.1)."""

    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.temp_db.close()
        self.db = DatabaseManager(db_path=self.temp_db.name)

    def tearDown(self):
        if os.path.exists(self.temp_db.name):
            os.remove(self.temp_db.name)

    def test_database_initialization_and_tables(self):
        """Verify Customer, Orders, and Delivery tables are created."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row["name"] for row in cursor.fetchall()]
            self.assertIn("Customer", tables)
            self.assertIn("Orders", tables)
            self.assertIn("Delivery", tables)

    def test_save_and_retrieve_order(self):
        """Test atomic order saving across all 3 tables."""
        order_id = self.db.save_order(
            customer_name="Sunil Silva",
            order_type="VIP",
            quantity=4,
            price_per_item=800.0,
            distance_km=5.0,
            phone="0779998888"
        )
        self.assertIsInstance(order_id, int)

        orders = self.db.search_orders(query="Sunil")
        self.assertEqual(len(orders), 1)
        o = orders[0]
        self.assertEqual(o["customer_name"], "Sunil Silva")
        self.assertEqual(o["order_type"], "VIP")
        # Food: 3200, Del: 250, Disc (20%): 640 -> Total: 2810.00
        self.assertEqual(o["total_payable"], 2810.00)

    def test_delete_order_cascade(self):
        """Test that deleting an order cascades to the Delivery table."""
        order_id = self.db.save_order("Test User", "Regular", 1, 1000.0, 2.0)
        
        # Verify exists
        self.assertEqual(len(self.db.search_orders(query="Test User")), 1)
        
        # Delete
        success = self.db.delete_order(order_id)
        self.assertTrue(success)
        
        # Verify deleted
        self.assertEqual(len(self.db.search_orders(query="Test User")), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
