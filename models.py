"""
FoodieExpress Order Management System
Module: models.py
Description: Object-Oriented implementation demonstrating the 4 Pillars of OOP:
             - Encapsulation: Bundling data and calculation methods inside classes.
             - Abstraction: Hiding internal pricing math behind total_payable().
             - Inheritance: Subclasses (RegularOrder, PremiumOrder, VIPOrder) extending Order.
             - Polymorphism: Overridden methods and uniform interface across order types.

Author: Junior Software Developer (QuickBite Solutions)
Unit: Unit 1 - Programming (LO2, M2, D2)
"""

from typing import Dict, Any, Optional
from datetime import datetime


class Customer:
    """
    Represents a FoodieExpress Customer entity.
    Encapsulates customer identity and membership type.
    """
    def __init__(self, name: str, phone: str = "", email: str = "", customer_type: str = "Regular", customer_id: Optional[int] = None):
        if not name or not name.strip():
            raise ValueError("Customer name cannot be empty.")
        self._customer_id = customer_id
        self._name = name.strip()
        self._phone = phone.strip()
        self._email = email.strip()
        self._customer_type = customer_type if customer_type in ["Regular", "Premium", "VIP"] else "Regular"
        self._created_at = datetime.now()

    @property
    def customer_id(self) -> Optional[int]:
        return self._customer_id

    @customer_id.setter
    def customer_id(self, val: int) -> None:
        self._customer_id = val

    @property
    def name(self) -> str:
        return self._name

    @property
    def phone(self) -> str:
        return self._phone

    @property
    def email(self) -> str:
        return self._email

    @property
    def customer_type(self) -> str:
        return self._customer_type

    def __str__(self) -> str:
        return f"Customer({self._name} [{self._customer_type}], Phone: {self._phone})"


class Order:
    """
    Base Order class encapsulating order attributes and business calculation rules.
    """
    DELIVERY_RATE: float = 50.0                # Rs. 50 per km
    FREE_DELIVERY_THRESHOLD: float = 5000.0    # Free delivery on orders > Rs. 5,000
    MAX_DELIVERY_DISTANCE: float = 20.0        # Max 20 km distance
    DISCOUNTS: Dict[str, float] = {
        "Regular": 0.0,
        "Premium": 0.10,
        "VIP": 0.20
    }

    def __init__(self, customer: str, order_type: str, quantity: int, price: float, distance_km: float, order_id: Optional[int] = None):
        """
        Initialize an Order instance with validation.
        """
        if not customer or not customer.strip():
            raise ValueError("Customer name is required.")
        if quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")
        if price <= 0:
            raise ValueError("Price per item must be positive.")
        if distance_km < 0:
            raise ValueError("Distance cannot be negative.")
        if distance_km > self.MAX_DELIVERY_DISTANCE:
            raise ValueError(f"Delivery distance ({distance_km:.1f} km) exceeds maximum limit of {self.MAX_DELIVERY_DISTANCE} km.")

        self._order_id = order_id
        self._customer = customer.strip()
        self._order_type = order_type if order_type in self.DISCOUNTS else "Regular"
        self._quantity = int(quantity)
        self._price = float(price)
        self._distance_km = float(distance_km)
        self._order_date = datetime.now()

    # --- Properties (Encapsulation) ---
    @property
    def order_id(self) -> Optional[int]:
        return self._order_id

    @order_id.setter
    def order_id(self, val: int) -> None:
        self._order_id = val

    @property
    def customer(self) -> str:
        return self._customer

    @property
    def order_type(self) -> str:
        return self._order_type

    @property
    def quantity(self) -> int:
        return self._quantity

    @property
    def price(self) -> float:
        return self._price

    @property
    def distance_km(self) -> float:
        return self._distance_km

    @property
    def order_date(self) -> datetime:
        return self._order_date

    # --- Business Calculation Methods (Abstraction) ---
    def food_cost(self) -> float:
        """Calculate total food cost."""
        return self._quantity * self._price

    def delivery_fee(self) -> float:
        """Calculate delivery fee with free delivery exemption."""
        if self.food_cost() > self.FREE_DELIVERY_THRESHOLD:
            return 0.0
        return self._distance_km * self.DELIVERY_RATE

    def discount_rate(self) -> float:
        """Retrieve discount percentage for the order type."""
        return self.DISCOUNTS.get(self._order_type, 0.0)

    def discount(self) -> float:
        """Calculate discount amount applied to food subtotal."""
        return self.food_cost() * self.discount_rate()

    def total_payable(self) -> float:
        """
        Calculate final net total payable:
        Total = Food Cost + Delivery Fee - Discount
        """
        return self.food_cost() + self.delivery_fee() - self.discount()

    def is_free_delivery(self) -> bool:
        """Check if order qualified for free delivery threshold."""
        return self.food_cost() > self.FREE_DELIVERY_THRESHOLD

    def get_breakdown(self) -> Dict[str, Any]:
        """Return formatted dictionary breakdown."""
        return {
            "customer": self._customer,
            "order_type": self._order_type,
            "quantity": self._quantity,
            "price_per_item": round(self._price, 2),
            "food_cost": round(self.food_cost(), 2),
            "distance_km": round(self._distance_km, 2),
            "delivery_fee": round(self.delivery_fee(), 2),
            "is_free_delivery": self.is_free_delivery(),
            "discount_rate": self.discount_rate(),
            "discount_amount": round(self.discount(), 2),
            "total_payable": round(self.total_payable(), 2)
        }

    def __str__(self) -> str:
        return (f"Order(Customer: '{self._customer}', Type: {self._order_type}, "
                f"Qty: {self._quantity}, Price: Rs. {self._price:.2f}, "
                f"Total: Rs. {self.total_payable():.2f})")


# --- Polymorphic Order Subclasses (Inheritance & Polymorphism) ---

class RegularOrder(Order):
    """Regular order with standard 0% discount."""
    def __init__(self, customer: str, quantity: int, price: float, distance_km: float, order_id: Optional[int] = None):
        super().__init__(customer, "Regular", quantity, price, distance_km, order_id)


class PremiumOrder(Order):
    """Premium order with guaranteed 10% discount."""
    def __init__(self, customer: str, quantity: int, price: float, distance_km: float, order_id: Optional[int] = None):
        super().__init__(customer, "Premium", quantity, price, distance_km, order_id)


class VIPOrder(Order):
    """VIP order with exclusive 20% discount."""
    def __init__(self, customer: str, quantity: int, price: float, distance_km: float, order_id: Optional[int] = None):
        super().__init__(customer, "VIP", quantity, price, distance_km, order_id)


class DeliveryRecord:
    """
    Represents a delivery transaction record linked to an order.
    """
    def __init__(self, order_id: int, distance_km: float, delivery_charge: float, is_free: bool, status: str = "Pending", delivery_id: Optional[int] = None):
        self.delivery_id = delivery_id
        self.order_id = order_id
        self.distance_km = distance_km
        self.delivery_charge = delivery_charge
        self.is_free = is_free
        self.status = status


def create_order(customer: str, order_type: str, quantity: int, price: float, distance_km: float) -> Order:
    """
    Factory helper function to instantiate the proper Order subclass (Polymorphism).
    """
    t = order_type.strip().upper()
    if "PREMIUM" in t:
        return PremiumOrder(customer, quantity, price, distance_km)
    elif "VIP" in t:
        return VIPOrder(customer, quantity, price, distance_km)
    else:
        return RegularOrder(customer, quantity, price, distance_km)


if __name__ == "__main__":
    print("=== Object-Oriented Model Verification ===")
    
    # Test case from Assignment Document (Code 3)
    # Order("Nimal", "Premium", 3, 500, 4) -> Expected Total: Rs. 1550.00
    test_order = Order("Nimal", "Premium", 3, 500, 4)
    print(f"Customer: {test_order.customer}")
    print(f"Food Cost: Rs. {test_order.food_cost():.2f}")
    print(f"Delivery Fee: Rs. {test_order.delivery_fee():.2f}")
    print(f"Discount: Rs. {test_order.discount():.2f}")
    print(f"Total Payable: Rs. {test_order.total_payable():.2f}")
    
    assert test_order.total_payable() == 1550.00, f"OOP calculation mismatch: {test_order.total_payable()}"
    print("OOP Order verification passed successfully!")
