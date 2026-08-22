"""
FoodieExpress Order Management System
Module: main.py
Description: Main entry point for the FoodieExpress Desktop Application.
             Initializes Tkinter window, attaches GUI controller, and starts event loop.

Author: QuickBite Solutions Engineering Team
Project: FoodieExpress Order Management System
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
