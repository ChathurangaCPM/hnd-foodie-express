"""
FoodieExpress Order Management System
Module: gui.py
Description: Event-Driven Graphical User Interface built with Python Tkinter.
             Implements responsive user interactions, live input validation,
             relational database integration, algorithm visualization, and itemised receipt printing.

Author: Junior Software Developer (QuickBite Solutions)
Unit: Unit 1 - Programming (LO2, LO3, LO4, P4, M3, D3, P5, P6)
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional, List, Dict, Any, Callable
import datetime
import csv

# Import our modular engines
from algorithms import generate_order_growth, calculate_bulk_cost
from procedural_engine import food_cost as proc_food_cost, delivery_fee as proc_delivery_fee, discount as proc_discount, total_payable as proc_total_payable
from models import Order, RegularOrder, PremiumOrder, VIPOrder, create_order
from database import DatabaseManager


# Modern High-Contrast Color Palette
PRIMARY_COLOR = "#1E293B"       # Deep Slate
ACCENT_COLOR = "#4F46E5"        # Royal Indigo
ACCENT_HOVER = "#4338CA"        # Indigo Dark
SECONDARY_COLOR = "#0284C7"     # Sky Blue 600
SECONDARY_HOVER = "#0369A1"     # Sky Blue 700
SUCCESS_COLOR = "#059669"       # Emerald Green 600
SUCCESS_HOVER = "#047857"       # Emerald Green 700
WARNING_COLOR = "#D97706"       # Amber 600
DANGER_COLOR = "#DC2626"        # Crimson 600
DANGER_HOVER = "#B91C1C"        # Crimson 700
BG_LIGHT = "#F8FAFC"            # Soft Canvas Light
CARD_BG = "#FFFFFF"             # Crisp Card White
TEXT_DARK = "#0F172A"           # Slate 900
TEXT_MUTED = "#64748B"          # Slate 500
BORDER_COLOR = "#E2E8F0"        # Light Border
BTN_NEUTRAL_BG = "#E2E8F0"      # Neutral Light Gray
BTN_NEUTRAL_HOVER = "#CBD5E1"   # Neutral Gray Hover


class ModernButton(tk.Frame):
    """
    A reliable cross-platform button widget ensuring 100% visible text,
    custom background colors, smooth hover animations, and click handling across macOS, Windows, and Linux.
    """
    def __init__(self, parent, text: str, command: Optional[Callable] = None,
                 bg: str = ACCENT_COLOR, fg: str = "#FFFFFF", hover_bg: str = ACCENT_HOVER,
                 font=("Helvetica", 10, "bold"), padx: int = 14, pady: int = 8,
                 relief: str = tk.FLAT, bd: int = 0, width: Optional[int] = None, **kwargs):
        super().__init__(parent, bg=bg, cursor="hand2", relief=relief, bd=bd, **kwargs)
        self.command = command
        self.default_bg = bg
        self.hover_bg = hover_bg
        self.default_fg = fg

        self.label = tk.Label(
            self,
            text=text,
            bg=bg,
            fg=fg,
            font=font,
            padx=padx,
            pady=pady,
            cursor="hand2"
        )
        if width:
            self.label.config(width=width)
        self.label.pack(fill=tk.BOTH, expand=True)

        # Bind event callbacks for click and hover states
        for widget in (self, self.label):
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

    def _on_click(self, event=None) -> None:
        if self.command:
            self.command()

    def _on_enter(self, event=None) -> None:
        self.config(bg=self.hover_bg)
        self.label.config(bg=self.hover_bg)

    def _on_leave(self, event=None) -> None:
        self.config(bg=self.default_bg)
        self.label.config(bg=self.default_bg)

    def config(self, **kwargs) -> None:
        if "text" in kwargs:
            self.label.config(text=kwargs.pop("text"))
        if "bg" in kwargs:
            new_bg = kwargs.pop("bg")
            self.default_bg = new_bg
            self.label.config(bg=new_bg)
            super().config(bg=new_bg)
        if "fg" in kwargs:
            self.label.config(fg=kwargs.pop("fg"))
        super().config(**kwargs)


class FoodieExpressGUI:
    """
    Main Event-Driven GUI Controller for FoodieExpress Order Management System.
    """
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("FoodieExpress Order Management System - QuickBite Solutions")
        self.root.geometry("1180x820")
        self.root.minsize(1050, 720)
        self.root.configure(bg=BG_LIGHT)

        # Initialize Database Manager
        self.db = DatabaseManager()

        # Preset Menu Items for Quick Order Selection
        self.menu_presets = {
            "Select from Menu...": (0.0, 1),
            "Chicken Biryani Special": (650.0, 1),
            "Double Cheese Burger Meal": (500.0, 1),
            "Seafood Pizza (Large)": (1400.0, 1),
            "Sri Lankan Rice & Curry": (450.0, 1),
            "Crispy Chicken Submarine": (550.0, 1),
            "Vegetable Kottu Roti": (400.0, 1),
            "Family Feast Catering Pack": (5200.0, 1),  # Automatically triggers free delivery threshold
            "Custom Item (Manual Entry)": (0.0, 1)
        }

        # Setup modern TTK styles
        self.setup_styles()

        # Build Main UI Components
        self.create_header()
        self.create_notebook_tabs()
        self.create_status_bar()

        # Bind keyboard shortcuts
        self.root.bind("<F5>", lambda e: self.refresh_database_view())
        self.root.bind("<Control-r>", lambda e: self.reset_order_form())

    def setup_styles(self) -> None:
        """Configures ttk styles for modern look and feel."""
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        # Configure Notebook tabs
        style.configure("TNotebook", background=BG_LIGHT, borderwidth=0)
        style.configure("TNotebook.Tab", background="#E2E8F0", foreground=TEXT_DARK,
                        padding=[18, 10], font=("Helvetica", 11, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT_COLOR)],
                  foreground=[("selected", "#FFFFFF")])

        # Configure Treeview table
        style.configure("Treeview",
                        background="#FFFFFF",
                        foreground=TEXT_DARK,
                        rowheight=28,
                        fieldbackground="#FFFFFF",
                        font=("Helvetica", 10))
        style.configure("Treeview.Heading",
                        background=PRIMARY_COLOR,
                        foreground="#FFFFFF",
                        font=("Helvetica", 10, "bold"),
                        padding=[6, 6])
        style.map("Treeview", background=[("selected", "#E0E7FF")], foreground=[("selected", TEXT_DARK)])

    def create_header(self) -> None:
        """Creates the brand top header banner."""
        header_frame = tk.Frame(self.root, bg=PRIMARY_COLOR, height=75, padx=25, pady=12)
        header_frame.pack(side=tk.TOP, fill=tk.X)

        title_box = tk.Frame(header_frame, bg=PRIMARY_COLOR)
        title_box.pack(side=tk.LEFT, fill=tk.Y)

        title_label = tk.Label(
            title_box,
            text="FoodieExpress",
            font=("Helvetica", 20, "bold"),
            fg="#FFFFFF",
            bg=PRIMARY_COLOR
        )
        title_label.pack(side=tk.LEFT)

        subtitle_label = tk.Label(
            title_box,
            text=" | Order Management System  •  QuickBite Solutions",
            font=("Helvetica", 11),
            fg="#94A3B8",
            bg=PRIMARY_COLOR
        )
        subtitle_label.pack(side=tk.LEFT, padx=(8, 0), pady=(4, 0))

        # Status badge - as requested: "Database connected"
        badge_frame = tk.Frame(header_frame, bg="#334155", padx=14, pady=6)
        badge_frame.pack(side=tk.RIGHT)
        self.badge_lbl = tk.Label(
            badge_frame,
            text="Database connected",
            font=("Helvetica", 9, "bold"),
            fg="#34D399",
            bg="#334155"
        )
        self.badge_lbl.pack()

    def create_notebook_tabs(self) -> None:
        """Creates the 4 main functional tabs."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 5))

        # Tab 1: POS Order Entry & Billing
        self.tab_order = tk.Frame(self.notebook, bg=BG_LIGHT)
        self.notebook.add(self.tab_order, text="  Order Billing & POS  ")
        self.build_order_tab()

        # Tab 2: Algorithms & Demand Forecasting
        self.tab_algorithms = tk.Frame(self.notebook, bg=BG_LIGHT)
        self.notebook.add(self.tab_algorithms, text="  Algorithms & Forecasting (LO3)  ")
        self.build_algorithms_tab()

        # Tab 3: Relational Database & Records Explorer
        self.tab_database = tk.Frame(self.notebook, bg=BG_LIGHT)
        self.notebook.add(self.tab_database, text="  Relational Database Explorer  ")
        self.build_database_tab()

        # Tab 4: System Architecture & Coding Standards
        self.tab_docs = tk.Frame(self.notebook, bg=BG_LIGHT)
        self.notebook.add(self.tab_docs, text="  Architecture & Paradigms  ")
        self.build_docs_tab()

    # =========================================================================
    # TAB 1: ORDER BILLING & POS SYSTEM
    # =========================================================================
    def build_order_tab(self) -> None:
        """Builds the order placement and itemised bill computation screen."""
        container = tk.Frame(self.tab_order, bg=BG_LIGHT)
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Left Column: Input Form (Card)
        left_card = tk.Frame(container, bg=CARD_BG, relief=tk.RIDGE, bd=1, padx=20, pady=20)
        left_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        form_title = tk.Label(left_card, text="New Order Details", font=("Helvetica", 14, "bold"), fg=PRIMARY_COLOR, bg=CARD_BG)
        form_title.pack(anchor="w", pady=(0, 15))

        form_grid = tk.Frame(left_card, bg=CARD_BG)
        form_grid.pack(fill=tk.X)

        # Customer Name
        tk.Label(form_grid, text="Customer Name *:", font=("Helvetica", 10, "bold"), bg=CARD_BG, fg=TEXT_DARK).grid(row=0, column=0, sticky="w", pady=6)
        self.ent_cust_name = ttk.Entry(form_grid, font=("Helvetica", 10), width=28)
        self.ent_cust_name.grid(row=0, column=1, sticky="w", pady=6, padx=(10, 0))
        self.ent_cust_name.insert(0, "Nimal Perera")

        # Contact Phone
        tk.Label(form_grid, text="Contact Phone:", font=("Helvetica", 10), bg=CARD_BG, fg=TEXT_MUTED).grid(row=1, column=0, sticky="w", pady=6)
        self.ent_cust_phone = ttk.Entry(form_grid, font=("Helvetica", 10), width=28)
        self.ent_cust_phone.grid(row=1, column=1, sticky="w", pady=6, padx=(10, 0))
        self.ent_cust_phone.insert(0, "077-1234567")

        # Order Type / Membership Tier
        tk.Label(form_grid, text="Customer Tier *:", font=("Helvetica", 10, "bold"), bg=CARD_BG, fg=TEXT_DARK).grid(row=2, column=0, sticky="w", pady=6)
        self.cmb_order_type = ttk.Combobox(form_grid, values=["Regular (0% Off)", "Premium (10% Off)", "VIP (20% Off)"], state="readonly", width=26)
        self.cmb_order_type.current(1)  # Default: Premium
        self.cmb_order_type.grid(row=2, column=1, sticky="w", pady=6, padx=(10, 0))
        self.cmb_order_type.bind("<<ComboboxSelected>>", lambda e: self.on_calculate(live=True))

        # Menu Preset Selector
        tk.Label(form_grid, text="Menu Item Preset:", font=("Helvetica", 10), bg=CARD_BG, fg=TEXT_MUTED).grid(row=3, column=0, sticky="w", pady=6)
        self.cmb_menu = ttk.Combobox(form_grid, values=list(self.menu_presets.keys()), state="readonly", width=26)
        self.cmb_menu.current(2)  # Double Cheese Burger Meal
        self.cmb_menu.grid(row=3, column=1, sticky="w", pady=6, padx=(10, 0))
        self.cmb_menu.bind("<<ComboboxSelected>>", self.on_menu_item_selected)

        # Quantity
        tk.Label(form_grid, text="Quantity (Items) *:", font=("Helvetica", 10, "bold"), bg=CARD_BG, fg=TEXT_DARK).grid(row=4, column=0, sticky="w", pady=6)
        self.spn_qty = ttk.Spinbox(form_grid, from_=1, to=100, width=26, font=("Helvetica", 10))
        self.spn_qty.set(3)
        self.spn_qty.grid(row=4, column=1, sticky="w", pady=6, padx=(10, 0))
        self.spn_qty.bind("<KeyRelease>", lambda e: self.on_calculate(live=True))
        self.spn_qty.bind("<ButtonRelease-1>", lambda e: self.on_calculate(live=True))

        # Unit Price
        tk.Label(form_grid, text="Price per Item (Rs.) *:", font=("Helvetica", 10, "bold"), bg=CARD_BG, fg=TEXT_DARK).grid(row=5, column=0, sticky="w", pady=6)
        self.ent_price = ttk.Entry(form_grid, font=("Helvetica", 10), width=28)
        self.ent_price.grid(row=5, column=1, sticky="w", pady=6, padx=(10, 0))
        self.ent_price.insert(0, "500.00")
        self.ent_price.bind("<KeyRelease>", lambda e: self.on_calculate(live=True))

        # Delivery Distance
        tk.Label(form_grid, text="Delivery Distance (km) *:\n(Max: 20 km)", font=("Helvetica", 10, "bold"), bg=CARD_BG, fg=TEXT_DARK).grid(row=6, column=0, sticky="nw", pady=6)
        dist_frame = tk.Frame(form_grid, bg=CARD_BG)
        dist_frame.grid(row=6, column=1, sticky="w", pady=6, padx=(10, 0))

        self.ent_distance = ttk.Entry(dist_frame, font=("Helvetica", 10), width=8)
        self.ent_distance.insert(0, "4.0")
        self.ent_distance.pack(side=tk.LEFT)
        self.ent_distance.bind("<KeyRelease>", lambda e: self.on_calculate(live=True))

        tk.Label(dist_frame, text="km", bg=CARD_BG, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=5)

        self.slider_distance = ttk.Scale(dist_frame, from_=0.0, to=20.0, orient=tk.HORIZONTAL, length=120, command=self.on_slider_change)
        self.slider_distance.set(4.0)
        self.slider_distance.pack(side=tk.LEFT, padx=(5, 0))

        # Policy Info Notice Box
        notice_frame = tk.Frame(left_card, bg="#F1F5F9", relief=tk.FLAT, padx=12, pady=8)
        notice_frame.pack(fill=tk.X, pady=(15, 10))
        notice_text = (
            "Business Pricing Rules:\n"
            "• Delivery Rate: Rs. 50 / km (Maximum Distance: 20 km)\n"
            "• Free Delivery: On all food orders exceeding Rs. 5,000.00\n"
            "• Discount Rates: Premium = 10% | VIP = 20% | Regular = 0%"
        )
        tk.Label(notice_frame, text=notice_text, font=("Helvetica", 9), justify=tk.LEFT, bg="#F1F5F9", fg="#334155").pack(anchor="w")

        # Action Buttons (Using ModernButton for crystal-clear visible text across all operating systems)
        btn_frame = tk.Frame(left_card, bg=CARD_BG)
        btn_frame.pack(fill=tk.X, pady=(15, 0))

        btn_calc = ModernButton(
            btn_frame,
            text="Calculate Total",
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            hover_bg=ACCENT_HOVER,
            command=lambda: self.on_calculate(live=False)
        )
        btn_calc.pack(side=tk.LEFT, padx=(0, 6))

        btn_save = ModernButton(
            btn_frame,
            text="Save & Record Order",
            bg=SUCCESS_COLOR,
            fg="#FFFFFF",
            hover_bg=SUCCESS_HOVER,
            command=self.on_place_order
        )
        btn_save.pack(side=tk.LEFT, padx=6)

        btn_reset = ModernButton(
            btn_frame,
            text="Reset Form",
            bg=BTN_NEUTRAL_BG,
            fg=TEXT_DARK,
            hover_bg=BTN_NEUTRAL_HOVER,
            command=self.reset_order_form
        )
        btn_reset.pack(side=tk.LEFT, padx=6)

        # Right Column: Itemised Cost Breakdown Display
        right_card = tk.Frame(container, bg=CARD_BG, relief=tk.RIDGE, bd=1, padx=20, pady=20)
        right_card.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        tk.Label(right_card, text="Itemised Cost Breakdown", font=("Helvetica", 14, "bold"), fg=PRIMARY_COLOR, bg=CARD_BG).pack(anchor="w", pady=(0, 10))

        # Free Delivery Announcement Banner (Hidden by default)
        self.banner_free_delivery = tk.Label(
            right_card,
            text="FREE DELIVERY APPLIED (Food Total > Rs. 5,000)!",
            font=("Helvetica", 10, "bold"),
            bg="#DCFCE7",
            fg="#15803D",
            pady=6,
            relief=tk.SOLID,
            bd=1
        )
        self.banner_free_delivery.pack(fill=tk.X, pady=(0, 10))
        self.banner_free_delivery.pack_forget()

        # Breakdown Cards Frame
        breakdown_box = tk.Frame(right_card, bg=CARD_BG)
        breakdown_box.pack(fill=tk.BOTH, expand=True)

        # Metric 1: Food Subtotal
        self.card_food = self.create_metric_row(breakdown_box, "Food Subtotal:", "Rs. 1,500.00", "3 items × Rs. 500.00")
        
        # Metric 2: Delivery Fee
        self.card_delivery = self.create_metric_row(breakdown_box, "Delivery Fee:", "Rs. 200.00", "4.0 km @ Rs. 50/km")
        
        # Metric 3: Discount
        self.card_discount = self.create_metric_row(breakdown_box, "Discount Applied:", "- Rs. 150.00", "Premium Tier (10%)", val_color=SUCCESS_COLOR)

        # Divider
        ttk.Separator(breakdown_box, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=12)

        # Metric 4: Total Payable (Prominent)
        total_frame = tk.Frame(breakdown_box, bg="#EEF2FF", padx=15, pady=12, relief=tk.SOLID, bd=1)
        total_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(total_frame, text="TOTAL PAYABLE AMOUNT", font=("Helvetica", 11, "bold"), fg=ACCENT_COLOR, bg="#EEF2FF").pack(anchor="w")
        self.lbl_grand_total = tk.Label(total_frame, text="Rs. 1,550.00", font=("Helvetica", 22, "bold"), fg=PRIMARY_COLOR, bg="#EEF2FF")
        self.lbl_grand_total.pack(anchor="e")

        # Validation status message
        self.lbl_validation_msg = tk.Label(
            right_card,
            text="All input parameters are valid within allowable operational limits.",
            font=("Helvetica", 9),
            fg=SUCCESS_COLOR,
            bg=CARD_BG,
            wraplength=400,
            justify=tk.LEFT
        )
        self.lbl_validation_msg.pack(anchor="w", pady=(0, 10))

        # Receipt Action Button
        btn_receipt = ModernButton(
            right_card,
            text="View Itemised Customer Receipt",
            bg=SECONDARY_COLOR,
            fg="#FFFFFF",
            hover_bg=SECONDARY_HOVER,
            command=self.show_receipt_dialog
        )
        btn_receipt.pack(fill=tk.X)

        # Initial live calculation
        self.on_calculate(live=True)

    def create_metric_row(self, parent: tk.Widget, title: str, default_val: str, subtitle: str, val_color: str = PRIMARY_COLOR) -> Dict[str, tk.Label]:
        """Helper to create a neat financial metric row."""
        frame = tk.Frame(parent, bg=CARD_BG, pady=4)
        frame.pack(fill=tk.X)

        left_side = tk.Frame(frame, bg=CARD_BG)
        left_side.pack(side=tk.LEFT)
        t_lbl = tk.Label(left_side, text=title, font=("Helvetica", 11, "bold"), fg=TEXT_DARK, bg=CARD_BG)
        t_lbl.pack(anchor="w")
        s_lbl = tk.Label(left_side, text=subtitle, font=("Helvetica", 9), fg=TEXT_MUTED, bg=CARD_BG)
        s_lbl.pack(anchor="w")

        v_lbl = tk.Label(frame, text=default_val, font=("Helvetica", 13, "bold"), fg=val_color, bg=CARD_BG)
        v_lbl.pack(side=tk.RIGHT, anchor="e")

        return {"title": t_lbl, "subtitle": s_lbl, "value": v_lbl}

    def on_menu_item_selected(self, event=None) -> None:
        """Auto-fills price when a menu preset is chosen."""
        choice = self.cmb_menu.get()
        if choice in self.menu_presets and choice not in ["Select from Menu...", "Custom Item (Manual Entry)"]:
            price, qty = self.menu_presets[choice]
            self.ent_price.delete(0, tk.END)
            self.ent_price.insert(0, f"{price:.2f}")
            self.on_calculate(live=True)

    def on_slider_change(self, val: str) -> None:
        """Syncs distance slider with text entry."""
        try:
            val_float = float(val)
            self.ent_distance.delete(0, tk.END)
            self.ent_distance.insert(0, f"{val_float:.1f}")
            self.on_calculate(live=True)
        except Exception:
            pass

    def validate_inputs(self) -> Optional[Dict[str, Any]]:
        """
        Validates form inputs against all business rules.
        Returns parsed values dict or None if invalid.
        """
        name = self.ent_cust_name.get().strip()
        if not name:
            self.lbl_validation_msg.config(text="Error: Customer Name cannot be empty.", fg=DANGER_COLOR)
            return None

        # Tier
        tier_raw = self.cmb_order_type.get()
        tier = "Regular"
        if "Premium" in tier_raw:
            tier = "Premium"
        elif "VIP" in tier_raw:
            tier = "VIP"

        # Quantity
        try:
            qty = int(self.spn_qty.get().strip())
            if qty <= 0:
                self.lbl_validation_msg.config(text="Error: Quantity must be a positive number (>= 1).", fg=DANGER_COLOR)
                return None
        except ValueError:
            self.lbl_validation_msg.config(text="Error: Quantity must be a valid integer.", fg=DANGER_COLOR)
            return None

        # Price
        try:
            price = float(self.ent_price.get().strip())
            if price <= 0:
                self.lbl_validation_msg.config(text="Error: Price must be greater than zero.", fg=DANGER_COLOR)
                return None
        except ValueError:
            self.lbl_validation_msg.config(text="Error: Price must be a valid number.", fg=DANGER_COLOR)
            return None

        # Distance
        try:
            dist = float(self.ent_distance.get().strip())
            if dist < 0:
                self.lbl_validation_msg.config(text="Error: Distance cannot be negative.", fg=DANGER_COLOR)
                return None
            if dist > 20.0:
                self.lbl_validation_msg.config(text=f"Error: Distance ({dist:.1f} km) exceeds maximum limit (20 km).", fg=DANGER_COLOR)
                return None
        except ValueError:
            self.lbl_validation_msg.config(text="Error: Distance must be a valid number.", fg=DANGER_COLOR)
            return None

        self.lbl_validation_msg.config(text="All input parameters are valid within allowable operational limits.", fg=SUCCESS_COLOR)
        return {
            "customer": name,
            "order_type": tier,
            "quantity": qty,
            "price": price,
            "distance_km": dist,
            "phone": self.ent_cust_phone.get().strip()
        }

    def on_calculate(self, live: bool = False) -> Optional[Order]:
        """
        Event handler for order calculation (combines OOP Order model with Procedural engine).
        """
        parsed = self.validate_inputs()
        if not parsed:
            if not live:
                messagebox.showerror("Input Validation Error", self.lbl_validation_msg.cget("text"))
            return None

        # Instantiate OOP Order object
        order_obj = create_order(
            customer=parsed["customer"],
            order_type=parsed["order_type"],
            quantity=parsed["quantity"],
            price=parsed["price"],
            distance_km=parsed["distance_km"]
        )

        # Update breakdown labels
        food_tot = order_obj.food_cost()
        del_fee = order_obj.delivery_fee()
        disc_amt = order_obj.discount()
        grand_tot = order_obj.total_payable()

        self.card_food["value"].config(text=f"Rs. {food_tot:,.2f}")
        self.card_food["subtitle"].config(text=f"{parsed['quantity']} item(s) × Rs. {parsed['price']:,.2f}")

        if order_obj.is_free_delivery():
            self.card_delivery["value"].config(text="FREE (Rs. 0.00)", fg=SUCCESS_COLOR)
            self.card_delivery["subtitle"].config(text=f"{parsed['distance_km']:.1f} km (Exempt > Rs. 5,000)")
            self.banner_free_delivery.pack(fill=tk.X, pady=(0, 10))
        else:
            self.card_delivery["value"].config(text=f"Rs. {del_fee:,.2f}", fg=PRIMARY_COLOR)
            self.card_delivery["subtitle"].config(text=f"{parsed['distance_km']:.1f} km @ Rs. 50.00/km")
            self.banner_free_delivery.pack_forget()

        if disc_amt > 0:
            rate_pct = int(order_obj.discount_rate() * 100)
            self.card_discount["value"].config(text=f"- Rs. {disc_amt:,.2f}", fg=SUCCESS_COLOR)
            self.card_discount["subtitle"].config(text=f"{order_obj.order_type} Tier ({rate_pct}% off food)")
        else:
            self.card_discount["value"].config(text="Rs. 0.00", fg=TEXT_MUTED)
            self.card_discount["subtitle"].config(text="Regular Tier (0% discount)")

        self.lbl_grand_total.config(text=f"Rs. {grand_tot:,.2f}")

        self.current_calculated_order = order_obj
        self.current_customer_phone = parsed["phone"]

        return order_obj

    def on_place_order(self) -> None:
        """Saves current validated order into the relational SQLite database."""
        order_obj = self.on_calculate(live=False)
        if not order_obj:
            return

        try:
            order_id = self.db.save_order(
                customer_name=order_obj.customer,
                order_type=order_obj.order_type,
                quantity=order_obj.quantity,
                price_per_item=order_obj.price,
                distance_km=order_obj.distance_km,
                phone=self.current_customer_phone
            )
            order_obj.order_id = order_id

            messagebox.showinfo(
                "Order Placed Successfully",
                f"Order #{order_id} has been recorded in the database!\n\n"
                f"Customer: {order_obj.customer}\n"
                f"Tier: {order_obj.order_type}\n"
                f"Total Amount: Rs. {order_obj.total_payable():,.2f}"
            )

            # Refresh Database tab view
            self.refresh_database_view()

            # Automatically offer to show receipt
            self.show_receipt_dialog(order_obj)

        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to save order to database:\n{str(e)}")

    def reset_order_form(self) -> None:
        """Resets the input form back to defaults."""
        self.ent_cust_name.delete(0, tk.END)
        self.ent_cust_name.insert(0, "")
        self.ent_cust_phone.delete(0, tk.END)
        self.cmb_order_type.current(0)
        self.cmb_menu.current(0)
        self.spn_qty.set(1)
        self.ent_price.delete(0, tk.END)
        self.ent_price.insert(0, "500.00")
        self.ent_distance.delete(0, tk.END)
        self.ent_distance.insert(0, "4.0")
        self.slider_distance.set(4.0)
        self.banner_free_delivery.pack_forget()
        self.on_calculate(live=True)

    def show_receipt_dialog(self, specific_order: Optional[Order] = None) -> None:
        """Opens a receipt preview modal dialog."""
        order = specific_order or getattr(self, "current_calculated_order", None)
        if not order:
            order = self.on_calculate(live=False)
            if not order:
                return

        receipt_win = tk.Toplevel(self.root)
        receipt_win.title(f"FoodieExpress Itemised Receipt - Order #{order.order_id or 'DRAFT'}")
        receipt_win.geometry("460x620")
        receipt_win.configure(bg="#F8FAFC")
        receipt_win.transient(self.root)
        receipt_win.grab_set()

        # Receipt Card
        card = tk.Frame(receipt_win, bg="#FFFFFF", padx=25, pady=25, relief=tk.RIDGE, bd=1)
        card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Header
        tk.Label(card, text="FOODIEEXPRESS", font=("Courier", 16, "bold"), fg=PRIMARY_COLOR, bg="#FFFFFF").pack()
        tk.Label(card, text="QuickBite Solutions Pvt Ltd", font=("Courier", 10), fg=TEXT_MUTED, bg="#FFFFFF").pack()
        tk.Label(card, text="Order & Delivery Receipt", font=("Courier", 10, "italic"), fg=TEXT_MUTED, bg="#FFFFFF").pack()
        
        sep = "-" * 42
        tk.Label(card, text=sep, font=("Courier", 10), fg=TEXT_MUTED, bg="#FFFFFF").pack(pady=4)

        # Meta
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        meta_text = (
            f"Date: {now_str}\n"
            f"Order Ref: #{order.order_id or 'DRAFT'}\n"
            f"Customer: {order.customer}\n"
            f"Membership: {order.order_type}\n"
            f"Delivery Distance: {order.distance_km:.1f} km"
        )
        tk.Label(card, text=meta_text, font=("Courier", 10), justify=tk.LEFT, fg=TEXT_DARK, bg="#FFFFFF").pack(anchor="w")
        tk.Label(card, text=sep, font=("Courier", 10), fg=TEXT_MUTED, bg="#FFFFFF").pack(pady=4)

        # Line items
        food_txt = f"{'Food (' + str(order.quantity) + 'x @ ' + f'{order.price:.2f})':<26} Rs. {order.food_cost():>8.2f}"
        del_txt = f"{'Delivery Fee (' + f'{order.distance_km:.1f}km)':<26} Rs. {order.delivery_fee():>8.2f}"
        disc_txt = f"{'Discount (' + order.order_type + ')':<26} -Rs.{order.discount():>8.2f}"
        
        tk.Label(card, text=food_txt, font=("Courier", 10), fg=TEXT_DARK, bg="#FFFFFF").pack(anchor="w")
        tk.Label(card, text=del_txt, font=("Courier", 10), fg=TEXT_DARK, bg="#FFFFFF").pack(anchor="w")
        tk.Label(card, text=disc_txt, font=("Courier", 10), fg=SUCCESS_COLOR, bg="#FFFFFF").pack(anchor="w")

        tk.Label(card, text=sep, font=("Courier", 10), fg=TEXT_MUTED, bg="#FFFFFF").pack(pady=4)

        # Grand Total
        total_txt = f"{'TOTAL PAYABLE:':<24} Rs. {order.total_payable():>10.2f}"
        tk.Label(card, text=total_txt, font=("Courier", 12, "bold"), fg=PRIMARY_COLOR, bg="#FFFFFF").pack(anchor="w")
        tk.Label(card, text=sep, font=("Courier", 10), fg=TEXT_MUTED, bg="#FFFFFF").pack(pady=4)

        if order.is_free_delivery():
            tk.Label(card, text="* Qualified for FREE Delivery Threshold", font=("Courier", 9, "bold"), fg=SUCCESS_COLOR, bg="#FFFFFF").pack()

        tk.Label(card, text="Thank you for ordering with FoodieExpress!\nwww.foodieexpress.lk", font=("Courier", 9), justify=tk.CENTER, fg=TEXT_MUTED, bg="#FFFFFF").pack(pady=(15, 0))

        # Close button
        btn_close = ModernButton(
            receipt_win,
            text="Close Receipt",
            bg=PRIMARY_COLOR,
            fg="#FFFFFF",
            hover_bg="#334155",
            command=receipt_win.destroy
        )
        btn_close.pack(pady=(0, 15))

    # =========================================================================
    # TAB 2: ALGORITHM LAB & FORECASTING (LO3 / P4 / D1)
    # =========================================================================
    def build_algorithms_tab(self) -> None:
        """Builds interactive simulator for Algorithm 1 and Algorithm 2."""
        container = tk.Frame(self.tab_algorithms, bg=BG_LIGHT)
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Split into Left & Right sections
        left_sub = tk.Frame(container, bg=CARD_BG, relief=tk.RIDGE, bd=1, padx=18, pady=18)
        left_sub.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        right_sub = tk.Frame(container, bg=CARD_BG, relief=tk.RIDGE, bd=1, padx=18, pady=18)
        right_sub.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        # -------------------------------------------------------------
        # Algorithm 1: Order Growth Sequence
        # -------------------------------------------------------------
        tk.Label(left_sub, text="Algorithm 1: Order Growth Sequence", font=("Helvetica", 13, "bold"), fg=PRIMARY_COLOR, bg=CARD_BG).pack(anchor="w")
        tk.Label(left_sub, text="Recurrence: O(n) = O(n-1) + O(n-2) | Time: O(n) | Space: O(n)", font=("Helvetica", 9), fg=TEXT_MUTED, bg=CARD_BG).pack(anchor="w", pady=(0, 10))

        # Alg 1 Inputs Frame
        a1_in_frame = tk.Frame(left_sub, bg=CARD_BG)
        a1_in_frame.pack(fill=tk.X, pady=5)

        tk.Label(a1_in_frame, text="Day 1 Seed:", font=("Helvetica", 9, "bold"), bg=CARD_BG).grid(row=0, column=0, sticky="w")
        self.ent_a1_d1 = ttk.Entry(a1_in_frame, width=8)
        self.ent_a1_d1.grid(row=0, column=1, padx=5, pady=3)
        self.ent_a1_d1.insert(0, "5")

        tk.Label(a1_in_frame, text="Day 2 Seed:", font=("Helvetica", 9, "bold"), bg=CARD_BG).grid(row=0, column=2, sticky="w", padx=(10, 0))
        self.ent_a1_d2 = ttk.Entry(a1_in_frame, width=8)
        self.ent_a1_d2.grid(row=0, column=3, padx=5, pady=3)
        self.ent_a1_d2.insert(0, "8")

        tk.Label(a1_in_frame, text="Total Days (n):", font=("Helvetica", 9, "bold"), bg=CARD_BG).grid(row=0, column=4, sticky="w", padx=(10, 0))
        self.ent_a1_days = ttk.Entry(a1_in_frame, width=8)
        self.ent_a1_days.grid(row=0, column=5, padx=5, pady=3)
        self.ent_a1_days.insert(0, "6")

        # Alg 1 Buttons
        a1_btn_box = tk.Frame(left_sub, bg=CARD_BG)
        a1_btn_box.pack(fill=tk.X, pady=8)

        btn_a1_run = ModernButton(
            a1_btn_box,
            text="Run Algorithm 1",
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            hover_bg=ACCENT_HOVER,
            padx=10,
            pady=5,
            command=self.run_algorithm_1
        )
        btn_a1_run.pack(side=tk.LEFT, padx=(0, 6))

        btn_a1_sample = ModernButton(
            a1_btn_box,
            text="Load Doc Sample (5, 8, 6)",
            bg=BTN_NEUTRAL_BG,
            fg=TEXT_DARK,
            hover_bg=BTN_NEUTRAL_HOVER,
            padx=10,
            pady=5,
            command=self.load_alg1_sample
        )
        btn_a1_sample.pack(side=tk.LEFT)

        # Alg 1 Step-by-Step Table
        tk.Label(left_sub, text="Dry-Run Step Execution Trace:", font=("Helvetica", 10, "bold"), fg=TEXT_DARK, bg=CARD_BG).pack(anchor="w", pady=(8, 2))
        
        self.tree_alg1 = ttk.Treeview(left_sub, columns=("day", "calc", "term", "seq"), show="headings", height=6)
        self.tree_alg1.heading("day", text="Day")
        self.tree_alg1.heading("calc", text="Calculation")
        self.tree_alg1.heading("term", text="Term")
        self.tree_alg1.heading("seq", text="Sequence so far")
        
        self.tree_alg1.column("day", width=45, anchor="center")
        self.tree_alg1.column("calc", width=100, anchor="center")
        self.tree_alg1.column("term", width=60, anchor="center")
        self.tree_alg1.column("seq", width=180, anchor="w")
        self.tree_alg1.pack(fill=tk.X, pady=(0, 8))

        # Alg 1 Canvas Graph
        tk.Label(left_sub, text="Visual Demand Curve (Dynamic Canvas):", font=("Helvetica", 10, "bold"), fg=TEXT_DARK, bg=CARD_BG).pack(anchor="w")
        self.canvas_growth = tk.Canvas(left_sub, bg="#0F172A", height=130, highlightthickness=0)
        self.canvas_growth.pack(fill=tk.BOTH, expand=True, pady=4)

        # -------------------------------------------------------------
        # Algorithm 2: Bulk Order Total Cost
        # -------------------------------------------------------------
        tk.Label(right_sub, text="Algorithm 2: Bulk Order Total Cost", font=("Helvetica", 13, "bold"), fg=PRIMARY_COLOR, bg=CARD_BG).pack(anchor="w")
        tk.Label(right_sub, text="Formula: Total = BasePrice × 0.9 × 0.8 × ... | Time: O(n) | Space: O(1)", font=("Helvetica", 9), fg=TEXT_MUTED, bg=CARD_BG).pack(anchor="w", pady=(0, 10))

        # Alg 2 Inputs Frame
        a2_in_frame = tk.Frame(right_sub, bg=CARD_BG)
        a2_in_frame.pack(fill=tk.X, pady=5)

        tk.Label(a2_in_frame, text="Base Unit Price (Rs.):", font=("Helvetica", 9, "bold"), bg=CARD_BG).grid(row=0, column=0, sticky="w")
        self.ent_a2_price = ttk.Entry(a2_in_frame, width=12)
        self.ent_a2_price.grid(row=0, column=1, padx=6, pady=3)
        self.ent_a2_price.insert(0, "100.00")

        tk.Label(a2_in_frame, text="Number of Items:", font=("Helvetica", 9, "bold"), bg=CARD_BG).grid(row=0, column=2, sticky="w", padx=(10, 0))
        self.ent_a2_items = ttk.Entry(a2_in_frame, width=8)
        self.ent_a2_items.grid(row=0, column=3, padx=6, pady=3)
        self.ent_a2_items.insert(0, "4")

        # Alg 2 Buttons
        a2_btn_box = tk.Frame(right_sub, bg=CARD_BG)
        a2_btn_box.pack(fill=tk.X, pady=8)

        btn_a2_run = ModernButton(
            a2_btn_box,
            text="Run Algorithm 2",
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            hover_bg=ACCENT_HOVER,
            padx=10,
            pady=5,
            command=self.run_algorithm_2
        )
        btn_a2_run.pack(side=tk.LEFT, padx=(0, 6))

        btn_a2_sample = ModernButton(
            a2_btn_box,
            text="Load Doc Sample (Rs.100, 4)",
            bg=BTN_NEUTRAL_BG,
            fg=TEXT_DARK,
            hover_bg=BTN_NEUTRAL_HOVER,
            padx=10,
            pady=5,
            command=self.load_alg2_sample
        )
        btn_a2_sample.pack(side=tk.LEFT)

        # Alg 2 Step-by-Step Table
        tk.Label(right_sub, text="Bulk Discount Step Trace:", font=("Helvetica", 10, "bold"), fg=TEXT_DARK, bg=CARD_BG).pack(anchor="w", pady=(8, 2))
        
        self.tree_alg2 = ttk.Treeview(right_sub, columns=("item", "calc", "factor", "running"), show="headings", height=6)
        self.tree_alg2.heading("item", text="Item (i)")
        self.tree_alg2.heading("calc", text="Calculation")
        self.tree_alg2.heading("factor", text="Factor")
        self.tree_alg2.heading("running", text="Running Total (Rs.)")

        self.tree_alg2.column("item", width=65, anchor="center")
        self.tree_alg2.column("calc", width=140, anchor="center")
        self.tree_alg2.column("factor", width=65, anchor="center")
        self.tree_alg2.column("running", width=130, anchor="e")
        self.tree_alg2.pack(fill=tk.X, pady=(0, 8))

        # Alg 2 Result Card
        self.box_alg2_res = tk.Frame(right_sub, bg="#F1F5F9", padx=15, pady=12, relief=tk.SOLID, bd=1)
        self.box_alg2_res.pack(fill=tk.X, pady=10)

        tk.Label(self.box_alg2_res, text="FINAL BULK ORDER COST:", font=("Helvetica", 10, "bold"), fg=PRIMARY_COLOR, bg="#F1F5F9").pack(anchor="w")
        self.lbl_alg2_final = tk.Label(self.box_alg2_res, text="Rs. 50.40", font=("Helvetica", 18, "bold"), fg=ACCENT_COLOR, bg="#F1F5F9")
        self.lbl_alg2_final.pack(anchor="e")

        # Initial runs for demonstration
        self.run_algorithm_1()
        self.run_algorithm_2()

    def load_alg1_sample(self) -> None:
        self.ent_a1_d1.delete(0, tk.END)
        self.ent_a1_d1.insert(0, "5")
        self.ent_a1_d2.delete(0, tk.END)
        self.ent_a1_d2.insert(0, "8")
        self.ent_a1_days.delete(0, tk.END)
        self.ent_a1_days.insert(0, "6")
        self.run_algorithm_1()

    def load_alg2_sample(self) -> None:
        self.ent_a2_price.delete(0, tk.END)
        self.ent_a2_price.insert(0, "100.00")
        self.ent_a2_items.delete(0, tk.END)
        self.ent_a2_items.insert(0, "4")
        self.run_algorithm_2()

    def run_algorithm_1(self) -> None:
        """Executes Algorithm 1 and renders table and visual chart."""
        try:
            d1 = int(self.ent_a1_d1.get().strip())
            d2 = int(self.ent_a1_d2.get().strip())
            days = int(self.ent_a1_days.get().strip())
            
            if days < 1 or days > 30:
                messagebox.showwarning("Range Limit", "Please enter days between 1 and 30 for visualization.")
                return

            seq = generate_order_growth(d1, d2, days)

            # Populate Treeview
            for item in self.tree_alg1.get_children():
                self.tree_alg1.delete(item)

            curr_seq = []
            for i, val in enumerate(seq, start=1):
                curr_seq.append(str(val))
                if i == 1:
                    calc_str = "seed value"
                elif i == 2:
                    calc_str = "seed value"
                else:
                    calc_str = f"{seq[i-2]} + {seq[i-3]}"

                self.tree_alg1.insert("", tk.END, values=(f"{i}", calc_str, f"{val}", ", ".join(curr_seq)))

            # Draw Graph on Canvas
            self.draw_growth_chart(seq)

        except ValueError as e:
            messagebox.showerror("Algorithm 1 Error", f"Invalid input: {str(e)}")

    def draw_growth_chart(self, seq: List[int]) -> None:
        """Draws a smooth line graph representing the growth sequence."""
        self.canvas_growth.delete("all")
        w = self.canvas_growth.winfo_width() or 450
        h = self.canvas_growth.winfo_height() or 130

        padding = 25
        max_val = max(seq) if seq else 1
        min_val = min(seq) if seq else 0
        val_range = max_val - min_val if max_val != min_val else 1

        points = []
        n = len(seq)
        dx = (w - 2 * padding) / (n - 1) if n > 1 else (w - 2 * padding)

        for i, val in enumerate(seq):
            x = padding + i * dx
            y = h - padding - ((val - min_val) / val_range) * (h - 2 * padding)
            points.append((x, y))

        # Draw grid lines
        for y_step in range(1, 4):
            gy = padding + y_step * (h - 2 * padding) / 4
            self.canvas_growth.create_line(padding, gy, w - padding, gy, fill="#334155", dash=(2, 2))

        # Draw connecting lines
        for i in range(len(points) - 1):
            self.canvas_growth.create_line(points[i][0], points[i][1], points[i+1][0], points[i+1][1], fill="#38BDF8", width=3, smooth=True)

        # Draw node circles and text
        for i, (x, y) in enumerate(points):
            self.canvas_growth.create_oval(x-4, y-4, x+4, y+4, fill="#F59E0B", outline="#FFFFFF", width=1.5)
            self.canvas_growth.create_text(x, y - 10, text=str(seq[i]), fill="#F8FAFC", font=("Helvetica", 8, "bold"))
            self.canvas_growth.create_text(x, h - 10, text=f"D{i+1}", fill="#94A3B8", font=("Helvetica", 7))

    def run_algorithm_2(self) -> None:
        """Executes Algorithm 2 and populates step breakdown."""
        try:
            price = float(self.ent_a2_price.get().strip())
            items = int(self.ent_a2_items.get().strip())

            if price <= 0 or items < 1:
                messagebox.showerror("Error", "Base price must be > 0 and items >= 1.")
                return

            for item in self.tree_alg2.get_children():
                self.tree_alg2.delete(item)

            total_cost = price
            discount_factor = 0.9

            self.tree_alg2.insert("", tk.END, values=("1 (init)", "base price", "-", f"{total_cost:,.2f}"))

            for i in range(2, items + 1):
                prev = total_cost
                total_cost *= discount_factor
                calc_txt = f"{prev:,.2f} × {discount_factor:.1f}"
                self.tree_alg2.insert("", tk.END, values=(f"{i}", calc_txt, f"{discount_factor:.1f}", f"{total_cost:,.2f}"))
                discount_factor = max(0.1, discount_factor - 0.1)

            final_val = round(total_cost, 2)
            self.lbl_alg2_final.config(text=f"Rs. {final_val:,.2f}")

        except ValueError as e:
            messagebox.showerror("Algorithm 2 Error", f"Invalid input: {str(e)}")

    # =========================================================================
    # TAB 3: RELATIONAL DATABASE & RECORDS EXPLORER
    # =========================================================================
    def build_database_tab(self) -> None:
        """Builds the database search, summary statistics, and records table."""
        container = tk.Frame(self.tab_database, bg=BG_LIGHT)
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Top Card: Search and Filter Bar
        search_card = tk.Frame(container, bg=CARD_BG, relief=tk.RIDGE, bd=1, padx=15, pady=12)
        search_card.pack(fill=tk.X, pady=(0, 10))

        tk.Label(search_card, text="Search & Filter Orders:", font=("Helvetica", 10, "bold"), fg=PRIMARY_COLOR, bg=CARD_BG).pack(side=tk.LEFT, padx=(0, 10))

        self.ent_search = ttk.Entry(search_card, width=22)
        self.ent_search.pack(side=tk.LEFT, padx=5)
        self.ent_search.bind("<KeyRelease>", lambda e: self.on_search_orders())

        tk.Label(search_card, text="Tier Filter:", font=("Helvetica", 9, "bold"), fg=TEXT_MUTED, bg=CARD_BG).pack(side=tk.LEFT, padx=(15, 5))
        self.cmb_filter_tier = ttk.Combobox(search_card, values=["All", "Regular", "Premium", "VIP"], state="readonly", width=10)
        self.cmb_filter_tier.current(0)
        self.cmb_filter_tier.pack(side=tk.LEFT, padx=5)
        self.cmb_filter_tier.bind("<<ComboboxSelected>>", lambda e: self.on_search_orders())

        btn_refresh = ModernButton(
            search_card,
            text="Refresh Records",
            bg=BTN_NEUTRAL_BG,
            fg=TEXT_DARK,
            hover_bg=BTN_NEUTRAL_HOVER,
            padx=10,
            pady=4,
            command=self.refresh_database_view
        )
        btn_refresh.pack(side=tk.RIGHT, padx=5)

        btn_export = ModernButton(
            search_card,
            text="Export to CSV",
            bg=SECONDARY_COLOR,
            fg="#FFFFFF",
            hover_bg=SECONDARY_HOVER,
            padx=10,
            pady=4,
            command=self.export_orders_csv
        )
        btn_export.pack(side=tk.RIGHT, padx=5)

        # Middle: Relational Treeview Table
        table_frame = tk.Frame(container, bg=CARD_BG, relief=tk.RIDGE, bd=1)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        columns = ("id", "customer", "tier", "qty", "price", "food_tot", "del_fee", "discount", "total", "dist", "date")
        self.tree_orders = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        
        self.tree_orders.heading("id", text="Order ID")
        self.tree_orders.heading("customer", text="Customer Name")
        self.tree_orders.heading("tier", text="Tier")
        self.tree_orders.heading("qty", text="Qty")
        self.tree_orders.heading("price", text="Price (Rs.)")
        self.tree_orders.heading("food_tot", text="Food Subtotal")
        self.tree_orders.heading("del_fee", text="Delivery Fee")
        self.tree_orders.heading("discount", text="Discount")
        self.tree_orders.heading("total", text="Total Payable")
        self.tree_orders.heading("dist", text="Dist (km)")
        self.tree_orders.heading("date", text="Date & Time")

        self.tree_orders.column("id", width=65, anchor="center")
        self.tree_orders.column("customer", width=140, anchor="w")
        self.tree_orders.column("tier", width=75, anchor="center")
        self.tree_orders.column("qty", width=45, anchor="center")
        self.tree_orders.column("price", width=85, anchor="e")
        self.tree_orders.column("food_tot", width=95, anchor="e")
        self.tree_orders.column("del_fee", width=85, anchor="e")
        self.tree_orders.column("discount", width=85, anchor="e")
        self.tree_orders.column("total", width=105, anchor="e")
        self.tree_orders.column("dist", width=70, anchor="center")
        self.tree_orders.column("date", width=140, anchor="center")

        # Scrollbars
        v_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_orders.yview)
        self.tree_orders.configure(yscrollcommand=v_scroll.set)
        
        self.tree_orders.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Context Action Bar
        action_bar = tk.Frame(container, bg=BG_LIGHT)
        action_bar.pack(fill=tk.X, pady=(0, 10))

        btn_view_receipt = ModernButton(
            action_bar,
            text="View Selected Order Receipt",
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            hover_bg=ACCENT_HOVER,
            padx=12,
            pady=4,
            command=self.on_view_selected_order_receipt
        )
        btn_view_receipt.pack(side=tk.LEFT, padx=(0, 6))

        btn_del_order = ModernButton(
            action_bar,
            text="Delete Selected Order",
            bg=DANGER_COLOR,
            fg="#FFFFFF",
            hover_bg=DANGER_HOVER,
            padx=12,
            pady=4,
            command=self.on_delete_selected_order
        )
        btn_del_order.pack(side=tk.LEFT, padx=6)

        # Bottom Analytics KPI Bar
        stats_card = tk.Frame(container, bg=PRIMARY_COLOR, padx=15, pady=10)
        stats_card.pack(fill=tk.X)

        self.lbl_kpi_orders = tk.Label(stats_card, text="Total Orders: 0", font=("Helvetica", 10, "bold"), fg="#FFFFFF", bg=PRIMARY_COLOR)
        self.lbl_kpi_orders.pack(side=tk.LEFT, padx=(0, 25))

        self.lbl_kpi_rev = tk.Label(stats_card, text="Total Revenue: Rs. 0.00", font=("Helvetica", 10, "bold"), fg="#34D399", bg=PRIMARY_COLOR)
        self.lbl_kpi_rev.pack(side=tk.LEFT, padx=25)

        self.lbl_kpi_avg = tk.Label(stats_card, text="Avg Order: Rs. 0.00", font=("Helvetica", 10, "bold"), fg="#38BDF8", bg=PRIMARY_COLOR)
        self.lbl_kpi_avg.pack(side=tk.LEFT, padx=25)

        self.lbl_kpi_disc = tk.Label(stats_card, text="Total Discounts: Rs. 0.00", font=("Helvetica", 10, "bold"), fg="#FBBF24", bg=PRIMARY_COLOR)
        self.lbl_kpi_disc.pack(side=tk.LEFT, padx=25)

        # Initial Load
        self.refresh_database_view()

    def refresh_database_view(self) -> None:
        """Reloads records and recalculates KPIs."""
        self.on_search_orders()
        self.update_kpi_summary()

    def on_search_orders(self) -> None:
        """Filters orders based on search bar and tier combobox."""
        query = self.ent_search.get().strip() if hasattr(self, "ent_search") else ""
        tier = self.cmb_filter_tier.get() if hasattr(self, "cmb_filter_tier") else "All"

        orders = self.db.search_orders(query, tier)

        for item in self.tree_orders.get_children():
            self.tree_orders.delete(item)

        for o in orders:
            del_text = "FREE (Rs. 0)" if o["is_free_delivery"] else f"Rs. {o['delivery_fee']:,.2f}"
            self.tree_orders.insert(
                "",
                tk.END,
                values=(
                    f"#{o['order_id']}",
                    o["customer_name"],
                    o["order_type"],
                    o["quantity"],
                    f"{o['price_per_item']:,.2f}",
                    f"{o['food_total']:,.2f}",
                    del_text,
                    f"-{o['discount_amount']:,.2f}" if o["discount_amount"] > 0 else "0.00",
                    f"Rs. {o['total_payable']:,.2f}",
                    f"{o['distance_km']:.1f}",
                    o["order_date"]
                )
            )

    def update_kpi_summary(self) -> None:
        """Updates summary statistics at the bottom of the database tab."""
        stats = self.db.get_summary_statistics()
        self.lbl_kpi_orders.config(text=f"Total Orders: {stats['total_orders']}")
        self.lbl_kpi_rev.config(text=f"Total Revenue: Rs. {stats['total_revenue']:,.2f}")
        self.lbl_kpi_avg.config(text=f"Avg Order: Rs. {stats['avg_order_value']:,.2f}")
        self.lbl_kpi_disc.config(text=f"Total Discounts: Rs. {stats['total_discounts']:,.2f}")

    def on_view_selected_order_receipt(self) -> None:
        """Generates receipt for whichever row is selected in Treeview."""
        selected = self.tree_orders.selection()
        if not selected:
            messagebox.showinfo("Selection Required", "Please select an order from the table to view its receipt.")
            return

        values = self.tree_orders.item(selected[0])["values"]
        order_id = int(str(values[0]).replace("#", ""))
        
        # Load from DB
        orders = self.db.search_orders(query=str(order_id))
        if not orders:
            return
        o = orders[0]

        order_obj = create_order(
            customer=o["customer_name"],
            order_type=o["order_type"],
            quantity=o["quantity"],
            price=o["price_per_item"],
            distance_km=o["distance_km"]
        )
        order_obj.order_id = o["order_id"]
        self.show_receipt_dialog(order_obj)

    def on_delete_selected_order(self) -> None:
        """Deletes selected order with confirmation prompt."""
        selected = self.tree_orders.selection()
        if not selected:
            messagebox.showinfo("Selection Required", "Please select an order to delete.")
            return

        values = self.tree_orders.item(selected[0])["values"]
        order_id = int(str(values[0]).replace("#", ""))

        if messagebox.askyesno("Confirm Deletion", f"Are you sure you want to permanently delete Order #{order_id}?"):
            success = self.db.delete_order(order_id)
            if success:
                messagebox.showinfo("Deleted", f"Order #{order_id} was successfully deleted.")
                self.refresh_database_view()
            else:
                messagebox.showerror("Error", "Failed to delete order.")

    def export_orders_csv(self) -> None:
        """Exports all database order records to a standard CSV file."""
        orders = self.db.get_all_orders()
        if not orders:
            messagebox.showinfo("Export Empty", "There are no orders in the database to export.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Spreadsheet", "*.csv"), ("All Files", "*.*")],
            initialfile=f"foodie_express_orders_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Order ID", "Customer Name", "Phone", "Tier", "Quantity",
                    "Unit Price (Rs.)", "Food Subtotal (Rs.)", "Delivery Fee (Rs.)",
                    "Discount Amount (Rs.)", "Total Payable (Rs.)", "Distance (km)",
                    "Free Delivery (1/0)", "Status", "Order Date"
                ])
                for o in orders:
                    writer.writerow([
                        o["order_id"], o["customer_name"], o["customer_phone"], o["order_type"],
                        o["quantity"], o["price_per_item"], o["food_total"], o["delivery_fee"],
                        o["discount_amount"], o["total_payable"], o["distance_km"],
                        o["is_free_delivery"], o["delivery_status"], o["order_date"]
                    ])

            messagebox.showinfo("Export Success", f"Successfully exported {len(orders)} orders to:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"An error occurred during export:\n{str(e)}")

    # =========================================================================
    # TAB 4: ARCHITECTURE, PARADIGMS & ACADEMIC DOCUMENTATION
    # =========================================================================
    def build_docs_tab(self) -> None:
        """Presents built-in academic documentation for LO1 - LO4 assessment criteria."""
        container = tk.Frame(self.tab_docs, bg=BG_LIGHT)
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        card = tk.Frame(container, bg=CARD_BG, relief=tk.RIDGE, bd=1, padx=20, pady=20)
        card.pack(fill=tk.BOTH, expand=True)

        txt = tk.Text(card, wrap=tk.WORD, font=("Courier", 10), bg="#F8FAFC", fg=TEXT_DARK, padx=15, pady=15)
        scroll = ttk.Scrollbar(card, orient=tk.VERTICAL, command=txt.yview)
        txt.configure(yscrollcommand=scroll.set)

        txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        docs_content = """================================================================================
FOODIEEXPRESS ORDER MANAGEMENT SYSTEM - TECHNICAL DOCUMENTATION
Developed for QuickBite Solutions | Pearson BTEC HND Unit 1: Programming
================================================================================

1. SYSTEM ARCHITECTURE & PARADIGM COMPARISON (LO2, M2, D2)
--------------------------------------------------------------------------------
This software seamlessly integrates all three primary programming paradigms:

A. PROCEDURAL PARADIGM (procedural_engine.py):
   • Characterised by top-down sequential execution of standalone pure functions.
   • Functions: food_cost(), delivery_fee(), discount(), total_payable().
   • Best Suited For: Linear, mathematical algorithms and straightforward calculations.

B. OBJECT-ORIENTED PARADIGM (models.py):
   • Built upon the 4 OOP Pillars:
     1. Encapsulation: Bundles order attributes (_quantity, _price) with methods.
     2. Abstraction: Hides intricate pricing rules behind the total_payable() API.
     3. Inheritance: RegularOrder, PremiumOrder, VIPOrder extend the Order base class.
     4. Polymorphism: Shared total_payable() interface with specialized tier behaviors.
   • Best Suited For: Scalable enterprise domain modeling, maintainability, and code reuse.

C. EVENT-DRIVEN PARADIGM (gui.py):
   • Driven by an asynchronous Event Loop (Tkinter mainloop()).
   • Decouples GUI layout from business logic; callbacks (on_calculate, on_place_order)
     trigger only when user actions (button clicks, key presses, slider events) occur.
   • Best Suited For: Modern interactive user interfaces.

--------------------------------------------------------------------------------
2. RELATIONAL DATABASE ARCHITECTURE (LO3, Activity 3.2)
--------------------------------------------------------------------------------
The relational SQLite backend (foodie_express.db) consists of 3 normalized tables:

• CUSTOMER TABLE: Stores customer profile, contact details, and tier status.
  CREATE TABLE Customer (
      customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      phone TEXT,
      email TEXT,
      customer_type TEXT DEFAULT 'Regular',
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
  );

• ORDERS TABLE: Stores transactional order data linked via foreign key to Customer.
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

• DELIVERY TABLE: Manages delivery distance, status, and fee exemptions per order.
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
3. ALGORITHM ANALYSIS & COMPLEXITY (LO1, LO3, D1)
--------------------------------------------------------------------------------
• ALGORITHM 1: Order Growth Sequence Generator
  - Recurrence: O(n) = O(n-1) + O(n-2)
  - Time Complexity: O(n) linear time via single iterative pass.
  - Space Complexity: O(n) sequence list.
  - Sample Output (5, 8, 6): [5, 8, 13, 21, 34, 55]

• ALGORITHM 2: Bulk Order Total Cost Calculator
  - Multiplies base price by progressively decreasing discount factors (0.9, 0.8, 0.7...)
  - Time Complexity: O(n) where n = number of bulk items.
  - Space Complexity: O(1) constant memory.
  - Sample Output (Rs. 100.00, 4 items): Rs. 50.40

--------------------------------------------------------------------------------
4. CODING STANDARDS & DEBUGGING PRACTICES (LO4, P5, P6, M4, D4)
--------------------------------------------------------------------------------
• PEP 8 Naming Conventions: snake_case for functions/variables, PascalCase for classes,
  UPPER_SNAKE_CASE for constants.
• Strict 4-space indentation for clean hierarchy and block structure.
• Defensive input validation and graceful try-except exception handling.
• Modular Separation of Concerns (SoC) across algorithms, models, database, and GUI.
================================================================================
"""
        txt.insert(tk.END, docs_content)
        txt.configure(state="disabled")

    # =========================================================================
    # STATUS BAR
    # =========================================================================
    def create_status_bar(self) -> None:
        """Creates the bottom application status bar."""
        status_frame = tk.Frame(self.root, bg="#E2E8F0", height=26, padx=15)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.lbl_status = tk.Label(
            status_frame,
            text="Ready  |  Keyboard Shortcuts: [F5] Refresh Database  |  [Ctrl+R] Reset Order Form",
            font=("Helvetica", 8),
            fg=TEXT_MUTED,
            bg="#E2E8F0"
        )
        self.lbl_status.pack(side=tk.LEFT)

        version_lbl = tk.Label(
            status_frame,
            text="QuickBite Solutions v1.0.0",
            font=("Helvetica", 8, "bold"),
            fg=TEXT_MUTED,
            bg="#E2E8F0"
        )
        version_lbl.pack(side=tk.RIGHT)
