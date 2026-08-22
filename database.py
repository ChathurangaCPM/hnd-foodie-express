"""
FoodieExpress Order Management System
Module: database.py
Description: Relational SQLite database management supporting the FoodieExpress system.
             Implements 3 normalized relational tables:
             1. Customer (stores customer profiles and contact info)
             2. Orders (records order transactions, prices, discounts, totals)
             3. Delivery (tracks delivery mileage, fees, status, and free delivery flags)

Author: Junior Software Developer (QuickBite Solutions)
Unit: Unit 1 - Programming (LO3, LO4, Activity 3.2 & 4.1)
"""

import sqlite3
import os
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime


DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "foodie_express.db")


class DatabaseManager:
    """
    Manages SQLite database connections, schema initialization, CRUD operations,
    and relational queries for FoodieExpress.
    """
    def __init__(self, db_path: str = DB_FILE):
        self.db_path = db_path
        self.init_database()

    def get_connection(self) -> sqlite3.Connection:
        """Create and return a database connection with foreign keys enabled."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self) -> None:
        """
        Initializes the 3 relational tables with primary and foreign key constraints.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # 1. Customer Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Customer (
                    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT,
                    email TEXT,
                    customer_type TEXT DEFAULT 'Regular' CHECK(customer_type IN ('Regular', 'Premium', 'VIP')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            # 2. Orders Table (Relational link to Customer)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Orders (
                    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    order_type TEXT NOT NULL CHECK(order_type IN ('Regular', 'Premium', 'VIP')),
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    price_per_item REAL NOT NULL CHECK(price_per_item > 0),
                    food_total REAL NOT NULL,
                    discount_amount REAL NOT NULL,
                    delivery_fee REAL NOT NULL,
                    total_payable REAL NOT NULL,
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES Customer(customer_id) ON DELETE CASCADE
                );
            """)
            
            # 3. Delivery Table (Relational link to Orders)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Delivery (
                    delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL UNIQUE,
                    distance_km REAL NOT NULL CHECK(distance_km >= 0 AND distance_km <= 20.0),
                    delivery_charge REAL NOT NULL,
                    is_free_delivery INTEGER NOT NULL CHECK(is_free_delivery IN (0, 1)),
                    delivery_status TEXT DEFAULT 'Delivered' CHECK(delivery_status IN ('Pending', 'In Transit', 'Delivered', 'Cancelled')),
                    FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE
                );
            """)
            
            # Create indexes for optimal lookup performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer ON Orders(customer_id);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_delivery_order ON Delivery(order_id);")
            
            conn.commit()

        # Seed sample data if database is fresh
        if self.count_orders() == 0:
            self.seed_sample_data()

    def save_order(self, customer_name: str, order_type: str, quantity: int,
                   price_per_item: float, distance_km: float, phone: str = "",
                   email: str = "") -> int:
        """
        Atomically saves a complete order transaction across Customer, Orders, and Delivery tables.
        
        Returns:
            int: The generated order_id.
        """
        # Calculate pricing values
        food_total = round(quantity * price_per_item, 2)
        
        # Free delivery rule: order food total > 5000 has 0 delivery fee
        is_free_delivery = 1 if food_total > 5000.0 else 0
        delivery_charge = 0.0 if is_free_delivery else round(distance_km * 50.0, 2)
        
        # Discounts: Regular = 0%, Premium = 10%, VIP = 20%
        discount_rate = {"Regular": 0.0, "Premium": 0.10, "VIP": 0.20}.get(order_type, 0.0)
        discount_amount = round(food_total * discount_rate, 2)
        
        total_payable = round(food_total + delivery_charge - discount_amount, 2)

        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            
            # Check or insert customer
            cursor.execute("SELECT customer_id FROM Customer WHERE name = ? COLLATE NOCASE", (customer_name.strip(),))
            row = cursor.fetchone()
            if row:
                customer_id = row["customer_id"]
                # Update phone/type if provided
                if phone or email:
                    cursor.execute("""
                        UPDATE Customer 
                        SET phone = COALESCE(NULLIF(?, ''), phone),
                            email = COALESCE(NULLIF(?, ''), email),
                            customer_type = ?
                        WHERE customer_id = ?
                    """, (phone, email, order_type, customer_id))
            else:
                cursor.execute("""
                    INSERT INTO Customer (name, phone, email, customer_type)
                    VALUES (?, ?, ?, ?)
                """, (customer_name.strip(), phone.strip(), email.strip(), order_type))
                customer_id = cursor.lastrowid

            # Insert Order record
            cursor.execute("""
                INSERT INTO Orders (
                    customer_id, order_type, quantity, price_per_item,
                    food_total, discount_amount, delivery_fee, total_payable, order_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now', 'localtime'))
            """, (customer_id, order_type, quantity, price_per_item, food_total, discount_amount, delivery_charge, total_payable))
            
            order_id = cursor.lastrowid

            # Insert Delivery record
            cursor.execute("""
                INSERT INTO Delivery (order_id, distance_km, delivery_charge, is_free_delivery, delivery_status)
                VALUES (?, ?, ?, ?, 'Delivered')
            """, (order_id, distance_km, delivery_charge, is_free_delivery))

            conn.commit()
            return order_id

        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def get_all_orders(self) -> List[Dict[str, Any]]:
        """
        Retrieves all orders joined with Customer and Delivery records.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    o.order_id,
                    c.name AS customer_name,
                    c.phone AS customer_phone,
                    o.order_type,
                    o.quantity,
                    o.price_per_item,
                    o.food_total,
                    o.discount_amount,
                    o.delivery_fee,
                    o.total_payable,
                    d.distance_km,
                    d.is_free_delivery,
                    d.delivery_status,
                    o.order_date
                FROM Orders o
                JOIN Customer c ON o.customer_id = c.customer_id
                JOIN Delivery d ON o.order_id = d.order_id
                ORDER BY o.order_id DESC
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def search_orders(self, query: str = "", order_type_filter: str = "All") -> List[Dict[str, Any]]:
        """
        Search and filter order records by customer name or order ID and membership tier.
        """
        sql = """
            SELECT 
                o.order_id,
                c.name AS customer_name,
                c.phone AS customer_phone,
                o.order_type,
                o.quantity,
                o.price_per_item,
                o.food_total,
                o.discount_amount,
                o.delivery_fee,
                o.total_payable,
                d.distance_km,
                d.is_free_delivery,
                d.delivery_status,
                o.order_date
            FROM Orders o
            JOIN Customer c ON o.customer_id = c.customer_id
            JOIN Delivery d ON o.order_id = d.order_id
            WHERE 1=1
        """
        params = []
        if query and query.strip():
            sql += " AND (c.name LIKE ? OR CAST(o.order_id AS TEXT) LIKE ?)"
            term = f"%{query.strip()}%"
            params.extend([term, term])
            
        if order_type_filter and order_type_filter != "All":
            sql += " AND o.order_type = ?"
            params.append(order_type_filter)
            
        sql += " ORDER BY o.order_id DESC"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]

    def delete_order(self, order_id: int) -> bool:
        """
        Deletes an order record by ID (cascades automatically to Delivery table).
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Orders WHERE order_id = ?", (order_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_summary_statistics(self) -> Dict[str, Any]:
        """
        Computes business analytics from database records.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    COUNT(o.order_id) AS total_orders,
                    COALESCE(SUM(o.total_payable), 0.0) AS total_revenue,
                    COALESCE(AVG(o.total_payable), 0.0) AS avg_order_value,
                    COALESCE(SUM(o.discount_amount), 0.0) AS total_discounts,
                    COALESCE(SUM(d.is_free_delivery), 0) AS free_delivery_count
                FROM Orders o
                LEFT JOIN Delivery d ON o.order_id = d.order_id
            """)
            row = cursor.fetchone()
            return {
                "total_orders": row["total_orders"],
                "total_revenue": round(row["total_revenue"], 2),
                "avg_order_value": round(row["avg_order_value"], 2),
                "total_discounts": round(row["total_discounts"], 2),
                "free_delivery_count": row["free_delivery_count"]
            }

    def count_orders(self) -> int:
        """Return the count of existing orders."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS cnt FROM Orders")
            return cursor.fetchone()["cnt"]

    def seed_sample_data(self) -> None:
        """
        Pre-populates sample test records to demonstrate relational features and assignment samples.
        """
        sample_orders = [
            # Assignment Document verified sample: Nimal, Premium, 3 items @ Rs. 500, 4 km -> Rs. 1550.00
            ("Nimal Perera", "Premium", 3, 500.0, 4.0, "0771234567", "nimal@example.com"),
            # Free delivery qualifying case (> Rs. 5000 food total): VIP, 6 items @ Rs. 1000, 12 km
            ("Kasun Fernando", "VIP", 6, 1000.0, 12.0, "0719876543", "kasun@example.com"),
            # Regular customer: 2 items @ Rs. 450, 5 km
            ("Amara Silva", "Regular", 2, 450.0, 5.0, "0765551234", "amara@example.com"),
            # Bulk catering: 10 items @ Rs. 600, 8 km, VIP tier
            ("Dilshan Jayawardena", "VIP", 10, 600.0, 8.0, "0784443210", "dilshan@example.com")
        ]
        
        for name, otype, qty, price, dist, phone, email in sample_orders:
            self.save_order(name, otype, qty, price, dist, phone, email)


if __name__ == "__main__":
    print("=== Relational Database Verification ===")
    db = DatabaseManager()
    stats = db.get_summary_statistics()
    print(f"Total Orders in DB: {stats['total_orders']}")
    print(f"Total Revenue: Rs. {stats['total_revenue']:.2f}")
    print(f"Average Order Value: Rs. {stats['avg_order_value']:.2f}")
    
    orders = db.get_all_orders()
    for o in orders[:2]:
        print(f"Order #{o['order_id']}: {o['customer_name']} [{o['order_type']}] -> Total: Rs. {o['total_payable']:.2f}")
        
    print("Database initialisation and verification complete!")
