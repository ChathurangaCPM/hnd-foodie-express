================================================================================
FOODIEEXPRESS ORDER MANAGEMENT SYSTEM
Developed by QuickBite Solutions | Pearson BTEC HND in Computing
Unit 1: Programming - Assignment 1
================================================================================

1. PROJECT OVERVIEW
--------------------------------------------------------------------------------
FoodieExpress is an enterprise order calculation and delivery management system 
developed by QuickBite Solutions. The software enables staff to handle customer 
food orders, compute accurate bill breakdowns (food costs, tiered discounts, 
mileage-based delivery fees, and free delivery promotions), execute demand 
forecasting algorithms, and persist relational transactional records in SQLite.

The software faithfully implements and demonstrates:
- Procedural Programming Paradigm (procedural_engine.py)
- Object-Oriented Programming Paradigm (models.py)
- Event-Driven Programming Paradigm with Tkinter GUI (gui.py & main.py)
- Algorithm 1: Order Growth Sequence Forecasting (O(n) = O(n-1) + O(n-2))
- Algorithm 2: Bulk Order Cost with Decreasing Discount Multipliers
- Normalized Relational Database (Customer, Orders, Delivery tables)

--------------------------------------------------------------------------------
2. PROJECT DIRECTORY STRUCTURE
--------------------------------------------------------------------------------
App/
├── main.py                 # Primary entry point to launch the Tkinter GUI
├── gui.py                  # Tkinter UI with POS Billing, Algorithm Lab, DB Explorer
├── algorithms.py           # Implementation of Algorithm 1 & Algorithm 2 (LO3, P4, D1)
├── procedural_engine.py    # Procedural paradigm implementation (Code 2)
├── models.py               # OOP Domain hierarchy & encapsulation (Code 3)
├── database.py             # SQLite relational database manager (Activity 3.2 & 4.1)
├── test_system.py          # Automated test suite (15 unit tests)
├── foodie_express.db       # Relational SQLite database (auto-created with seeds)
└── README.txt              # Complete instructions and assessment mapping

--------------------------------------------------------------------------------
3. HOW TO RUN THE APPLICATION
--------------------------------------------------------------------------------
Prerequisites:
- Python 3.8+ installed (Python 3.10 / 3.11 / 3.12 / 3.13 recommended)
- Standard Python libraries used: tkinter, sqlite3, unittest, csv (built into Python)

Step 1: Open Terminal / Command Prompt or open the folder in an IDE (VS Code / PyCharm).
Step 2: Navigate to the project directory:
        cd "/Volumes/CPM SSD55DD/HND/SEM01/Programming/App"

Step 3: Run the application:
        python3 main.py
        (or 'python main.py' on Windows)

Step 4: Run the automated unit test suite:
        python3 test_system.py

--------------------------------------------------------------------------------
4. KEY FEATURES & CAPABILITIES
--------------------------------------------------------------------------------
Tab 1: Order Billing & POS System
- Interactive inputs for Customer Name, Contact Number, and Customer Tier.
- Food Menu Presets dropdown (Biryani, Burgers, Pizza, Catering Packs) + Custom item.
- Quantity spinbox and Unit Price inputs.
- Delivery Distance slider & text entry with automatic limit validation (Max 20 km).
- Real-time automatic itemised cost calculation:
  * Food Subtotal = Quantity × Price
  * Delivery Fee = Distance (km) × Rs. 50 (Exempt / Rs. 0.00 if Food Subtotal > Rs. 5,000)
  * Discount = Food Subtotal × Tier Rate (Regular: 0%, Premium: 10%, VIP: 20%)
  * Total Payable = Food Subtotal + Delivery Fee - Discount
- Save & Record Order directly into SQLite relational database.
- Formal itemised receipt dialog with print-ready formatting.

Tab 2: Algorithm Lab & Demand Forecasting (LO3 / P4 / D1)
- Algorithm 1 (Order Growth Sequence):
  * Generates order progression where On = O(n-1) + O(n-2).
  * Real-time step-by-step trace table.
  * Dynamic visual line graph rendered on Tkinter Canvas.
  * Time Complexity: O(n) | Space Complexity: O(n)
- Algorithm 2 (Bulk Order Cost):
  * Multiplies base price by decreasing factors: Total = BasePrice × 0.9 × 0.8 × 0.7...
  * Real-time discount reduction table.
  * Time Complexity: O(n) | Space Complexity: O(1)

Tab 3: Relational Database Explorer
- Real-time search by customer name or order ID.
- Filter orders by customer tier (All, Regular, Premium, VIP).
- View relational records across Customer, Orders, and Delivery tables.
- Real-time KPI Analytics bar (Total Revenue, Orders, Avg Value, Total Discounts).
- View receipt for any past order, delete orders with cascading, or export to CSV.

Tab 4: System Architecture & Paradigms Guide
- Full documentation on Procedural vs OOP vs Event-Driven paradigms.
- Relational SQL Table schema definitions.
- Debugging practices and IDE tools walkthrough.

--------------------------------------------------------------------------------
5. RELATIONAL DATABASE SCHEMA (Activity 3.2)
--------------------------------------------------------------------------------
1. Customer Table:
   CREATE TABLE Customer (
       customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
       name TEXT NOT NULL,
       phone TEXT,
       email TEXT,
       customer_type TEXT DEFAULT 'Regular',
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );

2. Orders Table:
   CREATE TABLE Orders (
       order_id INTEGER PRIMARY KEY AUTOINCREMENT,
       customer_id INTEGER NOT NULL,
       order_type TEXT NOT NULL,
       quantity INTEGER NOT NULL,
       price_per_item REAL NOT NULL,
       food_total REAL NOT NULL,
       discount_amount REAL NOT NULL,
       delivery_fee REAL NOT NULL,
       total_payable REAL NOT NULL,
       order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       FOREIGN KEY (customer_id) REFERENCES Customer(customer_id) ON DELETE CASCADE
   );

3. Delivery Table:
   CREATE TABLE Delivery (
       delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,
       order_id INTEGER NOT NULL UNIQUE,
       distance_km REAL NOT NULL,
       delivery_charge REAL NOT NULL,
       is_free_delivery INTEGER NOT NULL,
       delivery_status TEXT DEFAULT 'Delivered',
       FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE
   );

--------------------------------------------------------------------------------
6. BTEC HND CRITERIA MAPPING
--------------------------------------------------------------------------------
LO1:
• P1, P2, M1, D1: Algorithms defined in algorithms.py, dry runs evaluated, Big-O 
  analysis documented and displayed in GUI Tab 2.

LO2:
• P3, M2, D2: Clear paradigm separation with procedural_engine.py (procedural),
  models.py (object-oriented), and gui.py (event-driven), critically compared in Tab 4.

LO3:
• P4, M3, D3: Full implementation of algorithms in Python IDE with Tkinter GUI,
  interactive canvas charts, and relational database persistence.

LO4:
• P5, P6, M4, D4: Defensive error handling, PEP 8 coding standards, 15 automated
  unit tests in test_system.py.

================================================================================
End of README.txt
================================================================================
