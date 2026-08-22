================================================================================
FOODIEEXPRESS ORDER MANAGEMENT SYSTEM
Developed by QuickBite Solutions Engineering Team
================================================================================

1. PROJECT OVERVIEW
--------------------------------------------------------------------------------
FoodieExpress is an enterprise order calculation and delivery management system 
developed by QuickBite Solutions. The software enables staff to handle customer 
food orders, compute accurate bill breakdowns (food costs, tiered discounts, 
mileage-based delivery fees, and free delivery promotions), execute demand 
forecasting algorithms, and persist relational transactional records in SQLite.

The software implements:
- Procedural Engine (procedural_engine.py)
- Object-Oriented Domain Architecture (models.py)
- Event-Driven Tkinter GUI (gui.py & main.py)
- Algorithm 1: Order Growth Sequence Forecasting (O(n) = O(n-1) + O(n-2))
- Algorithm 2: Bulk Order Cost with Decreasing Discount Multipliers
- Normalized Relational Database (Customer, Orders, Delivery tables)

--------------------------------------------------------------------------------
2. PROJECT DIRECTORY STRUCTURE
--------------------------------------------------------------------------------
hnd-foodie-express/
├── main.py                 # Primary entry point to launch the Tkinter GUI
├── gui.py                  # Tkinter UI with POS Billing, Algorithm Lab, DB Explorer
├── algorithms.py           # Implementation of Algorithm 1 & Algorithm 2
├── procedural_engine.py    # Procedural calculation functions
├── models.py               # OOP Domain hierarchy & encapsulation
├── database.py             # SQLite relational database manager
├── test_system.py          # Automated test suite (15 unit tests)
├── foodie_express.db       # Relational SQLite database (auto-created with seeds)
├── README.md               # GitHub repository markdown documentation
├── README.txt              # Application execution reference
└── .gitignore              # Git ignore file

--------------------------------------------------------------------------------
3. HOW TO DOWNLOAD AND RUN THE APPLICATION
--------------------------------------------------------------------------------
Prerequisites:
- Python 3.8+ installed (Python 3.10 / 3.11 / 3.12 / 3.13 recommended)
- Standard Python built-in libraries: tkinter, sqlite3, unittest, csv

Step 1: Clone the repository from GitHub:
        git clone https://github.com/ChathurangaCPM/hnd-foodie-express.git
        cd hnd-foodie-express

Step 2: Run the application:
        python3 main.py
        (or 'python main.py' on Windows)

Step 3: Run the automated unit test suite:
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

Tab 2: Demand Forecasting & Cost Algorithms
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

Tab 4: Architecture & Technical Documentation
- Technical documentation on Procedural vs OOP vs Event-Driven paradigms.
- Relational SQL Table schema definitions.
- Debugging practices and IDE tools walkthrough.

--------------------------------------------------------------------------------
5. RELATIONAL DATABASE SCHEMA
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

================================================================================
End of README.txt
================================================================================
