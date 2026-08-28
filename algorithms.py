"""
FoodieExpress Order Management System
Module: algorithms.py
Description: Core business and forecasting algorithms for FoodieExpress:
             - Algorithm 1: Order Growth Sequence (Fibonacci-type order trend prediction)
             - Algorithm 2: Bulk Order Cost Calculation (Iterative decreasing discount model)

Author: QuickBite Solutions Engineering Team
Project: FoodieExpress Order Management System
"""

from typing import List


def generate_order_growth(first_day: int, second_day: int, number_of_days: int) -> List[int]:
    """
    Algorithm 1 - Order Growth Sequence Generator.
    
    Generates a daily order sequence where each day's orders equal the sum
    of the previous two days: O(n) = O(n-1) + O(n-2).
    
    Time Complexity: O(n) - Single loop iterating from day 3 to number_of_days.
    Space Complexity: O(n) - List of size n storing the sequence values.
    
    Parameters:
        first_day (int): Orders recorded on Day 1 (seed 1, must be >= 0).
        second_day (int): Orders recorded on Day 2 (seed 2, must be >= 0).
        number_of_days (int): Total number of days to forecast (must be >= 1).
        
    Returns:
        List[int]: List containing the order counts for each day.
        
    Raises:
        ValueError: If input values are negative or number_of_days < 1.
    """
    if number_of_days < 1:
        raise ValueError("Number of days must be at least 1.")
    if first_day < 0 or second_day < 0:
        raise ValueError("Daily order counts cannot be negative.")
        
    if number_of_days == 1:
        return [first_day]
    if number_of_days == 2:
        return [first_day, second_day]
        
    sequence = [first_day, second_day]
    for day in range(3, number_of_days + 1):
        next_term = sequence[-1] + sequence[-2]
        sequence.append(next_term)
        
    return sequence


def calculate_bulk_cost(base_price: float, number_of_items: int) -> float:
    """
    Algorithm 2 - Bulk Order Total Cost Calculator.
    
    Calculates total cost for bulk orders where the base price is multiplied by
    progressively decreasing discount factors (0.9, 0.8, 0.7, etc.) for each
    additional item.
    
    Time Complexity: O(n) - Single loop over the number of items.
    Space Complexity: O(1) - Constant auxiliary memory for total and discount factor.
    
    Parameters:
        base_price (float): Base unit price of the item (must be > 0).
        number_of_items (int): Number of items in the bulk order (must be >= 1).
        
    Returns:
        float: Total payable cost rounded to 2 decimal places.
        
    Raises:
        ValueError: If base_price <= 0 or number_of_items < 1.
    """
    if base_price <= 0:
        raise ValueError("Base price must be greater than zero.")
    if number_of_items < 1:
        raise ValueError("Number of items must be at least 1.")

   
        
    total_cost = float(base_price)
    discount_factor = 0.9

    
    
    for item in range(2, number_of_items + 1):
        total_cost *= discount_factor
        discount_factor = max(0.1, discount_factor - 0.1)  # Safeguard discount floor
        
    return round(total_cost, 2)

    



if __name__ == "__main__":
    print("=== FoodieExpress Algorithm Verification & Outputs ===")
    
    # Test Algorithm 1 (Sample: 5, 8, 6 days)
    sample_growth = generate_order_growth(5, 8, 6)
    print(f"Order Growth Sequence (5, 8, 6): {sample_growth}")
    assert sample_growth == [5, 8, 13, 21, 34, 55], "Algorithm 1 failed assertion!"
    
    # Test Algorithm 2 (Sample: Rs. 100.00, 4 items)
    sample_bulk = calculate_bulk_cost(100.0, 4)
    print(f"Bulk Order Cost (Rs. 100.00, 4 items): Rs. {sample_bulk:.2f}")
    assert sample_bulk == 50.40, "Algorithm 2 failed assertion!"
    
    print("All algorithm verifications passed successfully!")
