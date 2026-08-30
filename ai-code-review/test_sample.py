import math
from typing import List, Optional

def calculate_factorial(n: int) -> int:
    """
    Calculate the factorial of a non-negative integer.
    
    Args:
        n (int): Non-negative integer.
        
    Returns:
        int: Factorial value of n.
        
    Raises:
        ValueError: If n is negative.
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("Factorial is only defined for non-negative integers.")
    return math.factorial(n)

def find_max(numbers: List[int | float]) -> Optional[int | float]:
    """
    Find and return the maximum value in a list of numbers.
    
    Args:
        numbers (List[int | float]): List of numbers to evaluate.
        
    Returns:
        Optional[int | float]: The maximum value, or None if the list is empty.
    """
    if not numbers:
        return None
    return max(numbers)

# Main execution
if __name__ == "__main__":
    numbers: List[int] = [3, 7, 2, 9, 1]
    print(f"Max number: {find_max(numbers)}")
    print(f"Factorial of 5: {calculate_factorial(5)}")