# FoodieExpress Order Management System

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Database](https://img.shields.io/badge/database-SQLite3-003B57.svg)](https://www.sqlite.org/)
[![GUI Framework](https://img.shields.io/badge/UI-Tkinter-brightgreen.svg)](https://docs.python.org/3/library/tkinter.html)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)]()
[![Tests](https://img.shields.io/badge/tests-15%20passed-success.svg)]()

A modular, cross-platform desktop application and Point-of-Sale (POS) order management system built for **FoodieExpress** by **QuickBite Solutions**. 

The system provides end-to-end order processing, real-time itemised billing, tiered discount logic, distance-based delivery calculations, demand forecasting algorithms, and relational SQLite transactional data persistence.

---

## Key Features

- **Order Billing & POS System**:
  - Live itemised calculation for food subtotal, delivery charges, discounts, and net payable amount.
  - Automatic discount rules based on customer membership tiers (`Regular: 0%`, `Premium: 10%`, `VIP: 20%`).
  - Distance-based delivery charge calculation (Rs. 50.00 / km) with maximum operational limit enforcement (20 km).
  - Free delivery threshold banner and fee exemption on food orders exceeding **Rs. 5,000.00**.
  - Printable itemised receipt preview modal.
- **Relational Database Management (SQLite3)**:
  - Normalized 3-table architecture (`Customer`, `Orders`, `Delivery`) with primary/foreign keys and cascade deletion.
  - ACID-compliant atomic transactions for order checkout.
  - Search by customer name or order ID, tier filtering, and CSV export.
- **Demand Forecasting & Cost Algorithms**:
  - **Algorithm 1 (Order Growth Sequence)**: $O(n) = O(n-1) + O(n-2)$ sequence generation with step-by-step trace and dynamic Tkinter Canvas line graph.
  - **Algorithm 2 (Bulk Order Pricing)**: Multiplicative decreasing discount model ($100 \times 0.9 \times 0.8 \times 0.7\dots$).
- **Multi-Paradigm Engineering**:
  - **Procedural Engine** (`procedural_engine.py`): Pure mathematical calculation procedures.
  - **Object-Oriented Architecture** (`models.py`): Encapsulated domain classes with inheritance and polymorphism (`Order`, `RegularOrder`, `PremiumOrder`, `VIPOrder`, `Customer`).
  - **Event-Driven UI** (`gui.py`): Asynchronous event loop with custom high-contrast `ModernButton` controls for cross-platform compatibility.

---

## Directory Structure

```
hnd-foodie-express/
├── main.py                 # Application launcher & Tkinter event loop entry point
├── gui.py                  # Event-driven Tkinter GUI (POS Billing, Lab, DB Explorer, Docs)
├── algorithms.py           # Core business & forecasting algorithm implementations
├── procedural_engine.py    # Procedural calculation engine (pure functions)
├── models.py               # Object-Oriented domain models and hierarchy
├── database.py             # Relational SQLite database manager and migrations
├── test_system.py          # Automated test suite (15 unit test cases)
├── foodie_express.db       # Relational SQLite database file (auto-generated)
├── README.md               # GitHub project documentation
├── README.txt              # Application execution reference
└── .gitignore              # Git ignore configuration
```

---

## Quick Start & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/ChathurangaCPM/hnd-foodie-express.git
cd hnd-foodie-express
```

### 2. Prerequisites
- **Python 3.8 or higher** (Python 3.10+ recommended).
- Standard Python built-in libraries: `tkinter`, `sqlite3`, `unittest`, `csv` (No external `pip` dependencies required).

### 3. Run the Application
```bash
python3 main.py
```
> *On Windows systems, execute `python main.py`.*

---

## Application Modules & Workflows

### 1. Order Billing & POS
- Enter customer details (Name, Contact Number) and select the customer tier (`Regular`, `Premium`, `VIP`).
- Select from preset menu items or manually input custom item pricing and quantity.
- Adjust the delivery mileage slider (0 to 20 km) with instant live recalculation.
- View real-time breakdown: Food Subtotal, Delivery Fee, Discount, and Total Payable.
- Save order to the SQLite relational database and generate a formatted receipt.

### 2. Demand Forecasting & Cost Algorithms
- **Algorithm 1 (Order Growth Sequence)**:
  - Inputs: Day 1 Seed, Day 2 Seed, Forecast Horizon ($n$ days).
  - Calculates iterative Fibonacci recurrence $O_n = O_{n-1} + O_{n-2}$.
  - Renders execution trace table alongside a dynamic Canvas line chart.
  - *Time Complexity:* $O(n)$ | *Space Complexity:* $O(n)$
- **Algorithm 2 (Bulk Order Pricing)**:
  - Inputs: Base Price, Number of Items.
  - Calculates diminishing factor total: $\text{Total} = \text{Base} \times 0.9 \times 0.8 \times 0.7\dots$
  - *Time Complexity:* $O(n)$ | *Space Complexity:* $O(1)$

### 3. Relational Database Explorer
- Search orders dynamically by customer name or numeric order ID.
- Filter records by membership tier (`All`, `Regular`, `Premium`, `VIP`).
- Live KPI summary bar: Total Orders, Total Revenue, Average Order Value, Total Discounts.
- View receipts, delete records with relational cascading, and export table data to CSV.

---

## Relational Database Schema

The SQLite backend (`foodie_express.db`) implements a 3-table normalized relational schema:

```sql
-- 1. Customer Table
CREATE TABLE IF NOT EXISTS Customer (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    customer_type TEXT DEFAULT 'Regular' CHECK(customer_type IN ('Regular', 'Premium', 'VIP')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Orders Table (Relational link to Customer)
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

-- 3. Delivery Table (Relational link to Orders)
CREATE TABLE IF NOT EXISTS Delivery (
    delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL UNIQUE,
    distance_km REAL NOT NULL CHECK(distance_km >= 0 AND distance_km <= 20.0),
    delivery_charge REAL NOT NULL,
    is_free_delivery INTEGER NOT NULL CHECK(is_free_delivery IN (0, 1)),
    delivery_status TEXT DEFAULT 'Delivered' CHECK(delivery_status IN ('Pending', 'In Transit', 'Delivered', 'Cancelled')),
    FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE
);
```

---

## Business Pricing Rules Matrix

| Parameter | Policy Rule | Notes |
| :--- | :--- | :--- |
| **Delivery Rate** | Rs. 50.00 per km | Calculated linearly based on distance |
| **Max Delivery Distance** | 20.0 km | Distance above 20 km is rejected by input validation |
| **Free Delivery Threshold** | Orders > Rs. 5,000.00 | Delivery charge is waived (Rs. 0.00) |
| **Regular Tier Discount** | 0% (0.0) | Standard base pricing |
| **Premium Tier Discount** | 10% (0.10) | Applied to food subtotal |
| **VIP Tier Discount** | 20% (0.20) | Applied to food subtotal |
| **Currency Format** | 2 decimal places | e.g., `Rs. 1,550.00` |

---

## Automated Testing & Quality Assurance

The system includes a unit test suite covering algorithms, mathematical formulas, domain models, and relational database transactions:

```bash
python3 test_system.py
```

### Test Output:
```text
test_algorithm_1_base_cases ... ok
test_algorithm_1_growth_sequence ... ok
test_algorithm_1_invalid_inputs ... ok
test_algorithm_2_bulk_cost ... ok
test_algorithm_2_invalid_inputs ... ok
test_algorithm_2_single_item ... ok
test_free_delivery_threshold_oop ... ok
test_order_oop_encapsulation_and_calculations ... ok
test_order_polymorphism_subclasses ... ok
test_sample_order_calculation ... ok
test_free_delivery_threshold ... ok
test_max_distance_validation ... ok
test_database_initialization_and_tables ... ok
test_delete_order_cascade ... ok
test_save_and_retrieve_order ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.020s

OK
```

---

## License

This project is open-source and licensed under the [MIT License](LICENSE).
