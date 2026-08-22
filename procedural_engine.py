"""
FoodieExpress Order Management System
Module: procedural_engine.py
Description: Procedural implementation of the FoodieExpress order calculation logic.
             Implements standalone, pure mathematical functions that execute in sequence.

Author: Junior Software Developer (QuickBite Solutions)
Unit: Unit 1 - Programming (LO2, M2, D2)
"""

from typing import Dict, Tuple

# Business Constants (as defined in Assignment Spec)
DELIVERY_RATE: float = 50.0                # Rs. 50 per km
FREE_DELIVERY_THRESHOLD: float = 5000.0    # Free delivery on orders > Rs. 5,000
MAX_DELIVERY_DISTANCE: float = 20.0        # Maximum serviceable delivery distance (20 km)
DISCOUNT_RATES: Dict[str, float] = {
    "Regular": 0.0,
    "Premium": 0.10,                       # 10% discount
    "VIP": 0.20                            # 20% discount
}


def food_cost(quantity: int, price_per_item: float) -> float:
    """
    Calculate the total cost of ordered food items.
    
    Parameters:
        quantity (int): Number of items ordered (must be >= 1).
        price_per_item (float): Unit price per food item (must be > 0).
        
    Returns:
        float: Total food cost.
    """
    if quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")
    if price_per_item <= 0:
        raise ValueError("Price per item must be greater than zero.")
        
    return quantity * price_per_item


def delivery_fee(distance_km: float, food_total: float) -> float:
    """
    Calculate delivery fee based on distance and free delivery threshold.
    
    Parameters:
        distance_km (float): Distance in kilometers (must be between 0 and 20 km).
        food_total (float): Subtotal food cost.
        
    Returns:
        float: Delivery fee in Rupees (Rs. 0.0 if food_total > Rs. 5,000).
    """
    if distance_km < 0:
        raise ValueError("Delivery distance cannot be negative.")
    if distance_km > MAX_DELIVERY_DISTANCE:
        raise ValueError(f"Delivery distance exceeds maximum limit of {MAX_DELIVERY_DISTANCE} km.")
        
    if food_total > FREE_DELIVERY_THRESHOLD:
        return 0.0
        
    return distance_km * DELIVERY_RATE


def discount(order_type: str, food_total: float) -> float:
    """
    Calculate discount amount based on customer order tier.
    
    Parameters:
        order_type (str): Customer tier ('Regular', 'Premium', or 'VIP').
        food_total (float): Subtotal food cost.
        
    Returns:
        float: Discount amount in Rupees.
    """
    rate = DISCOUNT_RATES.get(order_type, 0.0)
    return food_total * rate


def total_payable(quantity: int, price: float, distance_km: float, order_type: str) -> float:
    """
    Compute total payable amount using procedural workflow:
    Total = Food Cost + Delivery Fee - Discount
    
    Parameters:
        quantity (int): Number of food items.
        price (float): Price per item.
        distance_km (float): Delivery distance in km.
        order_type (str): Tier ('Regular', 'Premium', 'VIP').
        
    Returns:
        float: Net total payable amount.
    """
    food = food_cost(quantity, price)
    fee = delivery_fee(distance_km, food)
    disc = discount(order_type, food)
    return food + fee - disc


def get_full_breakdown(quantity: int, price: float, distance_km: float, order_type: str) -> Dict[str, float]:
    """
    Return comprehensive itemised bill dictionary.
    """
    food = food_cost(quantity, price)
    fee = delivery_fee(distance_km, food)
    disc = discount(order_type, food)
    payable = food + fee - disc
    
    return {
        "quantity": float(quantity),
        "price_per_item": float(price),
        "food_cost": round(food, 2),
        "distance_km": float(distance_km),
        "delivery_fee": round(fee, 2),
        "is_free_delivery": 1.0 if food > FREE_DELIVERY_THRESHOLD else 0.0,
        "discount_rate": DISCOUNT_RATES.get(order_type, 0.0),
        "discount_amount": round(disc, 2),
        "total_payable": round(payable, 2)
    }


if __name__ == "__main__":
    print("=== Procedural Engine Verification ===")
    # Verified Assignment Case: 3 items @ Rs. 500, 4 km delivery, Premium discount
    # Food: 3 * 500 = 1500
    # Delivery: 4 * 50 = 200
    # Discount: 1500 * 0.10 = 150
    # Total: 1500 + 200 - 150 = Rs. 1550.00
    result = total_payable(3, 500.0, 4.0, "Premium")
    print(f"Total payable: Rs. {result:.2f}")
    assert result == 1550.00, f"Expected 1550.00, got {result}"
    print("Procedural verification successful!")
