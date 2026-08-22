"""
FoodieExpress Order Management System
Module: main.py
Description: Main entry point for the FoodieExpress Desktop Application.
             Initializes Tkinter window, attaches GUI controller, and starts event loop.

Author: Junior Software Developer (QuickBite Solutions)
Unit: Pearson BTEC HND Unit 1: Programming (LO3, P4)
"""

import sys
import tkinter as tk
from gui import FoodieExpressGUI


def main() -> None:
    """
    Launch the FoodieExpress Order Management System application.
    """
    try:
        root = tk.Tk()
        app = FoodieExpressGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"Error launching FoodieExpress application: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
