# FoodieExpress Order Management System

**Developed by:** QuickBite Solutions  
**Target Unit:** Pearson BTEC HND in Computing — Unit 1: Programming  
**Assignment:** FoodieExpress Order Management System (Algorithms, Paradigms & Implementation)  

---

## 1. Project Overview

The **FoodieExpress Order Management System** is a complete, production-grade Python desktop application built with **Tkinter** and **SQLite**. It demonstrates all key criteria required in BTEC HND Unit 1 (LO1–LO4, P1–P6, M1–M4, D1–D4):

1. **Algorithms Implementation (LO3, P4, D1)**:
   - **Algorithm 1 (Order Growth Sequence)**: $O(n) = O(n-1) + O(n-2)$ forecasting sequence with dry-run trace table & dynamic Tkinter Canvas growth chart.
   - **Algorithm 2 (Bulk Order Total Cost)**: Decreasing discount factors calculation ($100 \times 0.9 \times 0.8 \times 0.7\dots$).
2. **Programming Paradigms (LO2, P3, M2, D2)**:
   - **Procedural Paradigm** (`procedural_engine.py`): Standalone mathematical procedures.
   - **Object-Oriented Paradigm** (`models.py`): 4 pillars of OOP (Encapsulation, Abstraction, Inheritance, and Polymorphism).
   - **Event-Driven Paradigm** (`gui.py`): Asynchronous Tkinter GUI event loop and event bindings.
3. **Relational Database Design (Activity 3.2 & 4.1)**:
   - Normalized 3-table schema (`Customer`, `Orders`, `Delivery`) with Primary Keys, Foreign Keys, cascades, and ACID transactions.
4. **Input Validation & Business Rules**:
   - Rs. 50/km delivery fee, 20 km maximum distance limit, Free delivery for food orders > Rs. 5,000, and Tier discounts (Regular 0%, Premium 10%, VIP 20%).

---

## 2. File & Directory Structure

```
App/
├── main.py                 # Application launcher & Tkinter event loop
├── gui.py                  # Event-driven Tkinter GUI (POS Billing, Lab, DB Explorer, Docs)
├── algorithms.py           # Core Algorithm 1 & Algorithm 2 implementations
├── procedural_engine.py    # Procedural paradigm implementation (Code 2)
├── models.py               # Object-Oriented paradigm hierarchy & domain entities (Code 3)
├── database.py             # Relational SQLite database manager (Activity 3.2 & 4.1)
├── test_system.py          # Automated unit test suite (15 passing tests)
├── foodie_express.db       # Relational SQLite database file
├── README.txt              # Standard text instructions for submission
└── README.md               # Markdown documentation
```

---

## 3. How to Run the Software

### Requirements
- Python 3.8+ (No external third-party dependencies required; uses standard `tkinter` and `sqlite3`).

### Running the GUI App
```bash
# 1. Open Terminal or Command Prompt in the App folder
cd "/Volumes/CPM SSD55DD/HND/SEM01/Programming/App"

# 2. Run the main script
python3 main.py
```

### Running the Test Suite
```bash
python3 test_system.py
```

---

## 4. Application Tabs & Features

### Tab 1: Order Billing & POS
- Enter Customer Name, Phone, and Tier (Regular, Premium, VIP).
- Select menu item presets or enter custom item price and quantity.
- Adjust distance slider (0 to 20 km) with instant live recalculation.
- View clear breakdown: Food Subtotal, Delivery Fee, Discount, and Total Payable.
- Free Delivery indicator triggers automatically when food total exceeds Rs. 5,000.
- Save order to database and preview/print itemised receipt.

### Tab 2: Algorithm Lab & Forecasting (LO3 / P4)
- **Algorithm 1**: Order Growth Sequence ($5, 8, 13, 21, 34, 55\dots$).
  - Trace table showing step-by-step evaluation.
  - Interactive graphical curve on Tkinter Canvas.
- **Algorithm 2**: Bulk Order Cost ($100 \times 0.9 \times 0.8 \times 0.7 = \text{Rs. } 50.40$).
  - Step breakdown table of discount factors.

### Tab 3: Relational Database Explorer
- Search orders by customer name or ID.
- Filter by customer tier.
- View relational records from `Customer`, `Orders`, and `Delivery` tables.
- Real-time KPI summary (Total Orders, Revenue, Average Order Value, Discounts).
- Delete records or export to CSV.

### Tab 4: Architecture, Paradigms & IDE Guide
- Theoretical and practical comparison between Procedural, OOP, and Event-Driven paradigms.
- SQL table schemas and relationship documentation.
- Debugging best practices (Breakpoints, Variable Inspection, Call Stack).

---

## 5. Verification & Test Results

All 15 automated test cases pass:
```text
test_algorithm_1_assignment_sample ... ok
test_algorithm_1_base_cases ... ok
test_algorithm_1_invalid_inputs ... ok
test_algorithm_2_assignment_sample ... ok
test_algorithm_2_invalid_inputs ... ok
test_algorithm_2_single_item ... ok
test_free_delivery_threshold_oop ... ok
test_order_oop_encapsulation_and_calculations ... ok
test_order_polymorphism_subclasses ... ok
test_assignment_sample_calculation ... ok
test_free_delivery_threshold ... ok
test_max_distance_validation ... ok
test_database_initialization_and_tables ... ok
test_delete_order_cascade ... ok
test_save_and_retrieve_order ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.025s

OK
```
