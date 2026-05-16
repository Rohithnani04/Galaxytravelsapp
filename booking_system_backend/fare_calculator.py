"""
Fare Calculator Module
Handles age-based fare calculation with configurable discount rules.
"""
from datetime import date
from typing import Literal

# Passenger type definitions
PassengerType = Literal["infant", "child", "kids", "adult", "senior"]

# Default discount configuration (percentage off base fare)
DEFAULT_DISCOUNTS = {
    "infant": 100.0,  # Free or minimal (100% discount) - No seat required
    "child": 30.0,    # 30% discount for ages 4-8
    "kids": 0.0,      # No discount for ages 8-12 (normal fare)
    "adult": 0.0,     # No discount for ages 12-60
    "senior": 20.0,   # 20% discount for ages 60+ (configurable)
}

# Age range definitions (inclusive lower, exclusive upper, except senior)
AGE_RANGES = {
    "infant": (0, 4),    # 0-3 years (0 to <4)
    "child": (4, 8),     # 4-7 years (4 to <8)
    "kids": (8, 12),     # 8-11 years (8 to <12)
    "adult": (12, 60),   # 12-59 years (12 to <60)
    "senior": (60, 150), # 60+ years (60 and above)
}

# Seat requirement by passenger type
SEAT_REQUIRED = {
    "infant": False,  # Infants travel on adult's lap
    "child": True,
    "kids": True,
    "adult": True,
    "senior": True,
}


def calculate_age_from_dob(dob_str: str) -> float:
    """
    Calculate age in years from date of birth string.
    
    Args:
        dob_str: Date of birth in ISO format (YYYY-MM-DD)
        
    Returns:
        Age in years (float with decimal precision)
        
    Raises:
        ValueError: If date format is invalid
    """
    try:
        dob = date.fromisoformat(dob_str)
        today = date.today()
        age_years = (today - dob).days / 365.25
        return age_years
    except ValueError as e:
        raise ValueError(f"Invalid date format. Expected YYYY-MM-DD, got: {dob_str}") from e


def classify_passenger_type(age_years: float) -> PassengerType:
    """
    Classify passenger type based on age.
    
    Args:
        age_years: Age in years (can be decimal)
        
    Returns:
        PassengerType: One of "infant", "child", "kids", "adult", "senior"
        
    Note:
        Age boundaries are inclusive on lower end, exclusive on upper end,
        except for the last category (senior) which is inclusive on both ends.
    """
    if age_years < 0:
        raise ValueError("Age cannot be negative")
    
    # Check each age range
    for ptype, (min_age, max_age) in AGE_RANGES.items():
        if ptype == "senior":
            # Senior is the last category, inclusive on both ends
            if age_years >= min_age:
                return ptype  # type: ignore
        else:
            # Other categories: inclusive lower, exclusive upper
            if min_age <= age_years < max_age:
                return ptype  # type: ignore
    
    # Fallback to adult if somehow not matched (shouldn't happen)
    return "adult"


def calculate_fare(
    base_fare: int,
    passenger_type: PassengerType,
    discount_config: dict[PassengerType, float] | None = None
) -> tuple[int, float, int]:
    """
    Calculate final fare based on passenger type and discount rules.
    
    Args:
        base_fare: Base fare amount in currency units
        passenger_type: Type of passenger
        discount_config: Optional custom discount configuration (percentage)
        
    Returns:
        Tuple of (final_fare, discount_percentage, discount_amount)
        
    Example:
        >>> calculate_fare(5000, "child")
        (3500, 30.0, 1500)
        
        >>> calculate_fare(5000, "senior")
        (4000, 20.0, 1000)
    """
    # Use default discounts if not provided
    discounts = discount_config or DEFAULT_DISCOUNTS
    
    # Get discount percentage for this passenger type
    discount_percentage = discounts.get(passenger_type, 0.0)
    
    # Calculate discount amount
    discount_amount = int(base_fare * (discount_percentage / 100))
    
    # Calculate final fare
    final_fare = base_fare - discount_amount
    
    return final_fare, discount_percentage, discount_amount


def get_passenger_label(passenger_type: PassengerType, discount_percentage: float) -> str:
    """
    Get display label for passenger type with discount information.
    
    Args:
        passenger_type: Type of passenger
        discount_percentage: Discount percentage applied
        
    Returns:
        Human-readable label string
    """
    labels = {
        "infant": "Infant - No Seat Required",
        "child": f"Child Fare Applied ({discount_percentage:.0f}% Discount)",
        "kids": "Kids Fare",
        "adult": "Adult Fare",
        "senior": f"Senior Citizen Discount Applied ({discount_percentage:.0f}% Off)",
    }
    return labels.get(passenger_type, "Standard Fare")


def requires_seat(passenger_type: PassengerType) -> bool:
    """
    Check if passenger type requires a seat allocation.
    
    Args:
        passenger_type: Type of passenger
        
    Returns:
        True if seat is required, False otherwise
    """
    return SEAT_REQUIRED.get(passenger_type, True)


def validate_passenger_data(
    passenger_type: PassengerType,
    dob_str: str,
    name: str
) -> tuple[bool, str | None]:
    """
    Validate passenger data for booking.
    
    Args:
        passenger_type: Type of passenger
        dob_str: Date of birth in ISO format
        name: Passenger name
        
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
    """
    # Validate name
    if not name or not name.strip():
        return False, "Passenger name is required"
    
    # Validate date of birth
    if not dob_str:
        return False, "Date of birth is required"
    
    try:
        age_years = calculate_age_from_dob(dob_str)
    except ValueError as e:
        return False, str(e)
    
    # Validate age is not negative or in future
    if age_years < 0:
        return False, "Date of birth cannot be in the future"
    
    # Validate age matches passenger type
    calculated_type = classify_passenger_type(age_years)
    if calculated_type != passenger_type:
        expected_range = AGE_RANGES[passenger_type]
        return False, f"Age {age_years:.1f} years does not match passenger type '{passenger_type}'. Expected age range: {expected_range[0]}-{expected_range[1]} years."
    
    return True, None


def validate_infant_with_adult(
    passenger_type: PassengerType,
    has_adult_in_booking: bool
) -> tuple[bool, str | None]:
    """
    Validate that infant passengers are accompanied by an adult.
    
    Args:
        passenger_type: Type of passenger being booked
        has_adult_in_booking: Whether there's at least one adult in the booking
        
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
        
    Note:
        Infants (0-3 years) cannot travel alone and must be accompanied by an adult.
        At least one adult (12-60 years) must be present in the booking.
    """
    if passenger_type == "infant" and not has_adult_in_booking:
        return False, "Infant passengers must be accompanied by at least one adult (12-60 years). Please add an adult passenger to the booking."
    
    return True, None


def get_fare_breakdown_summary(
    base_fare: int,
    passenger_type: PassengerType,
    discount_percentage: float,
    discount_amount: int,
    final_fare: int
) -> dict:
    """
    Generate a comprehensive fare breakdown summary for display.
    
    Args:
        base_fare: Original fare before discount
        passenger_type: Type of passenger
        discount_percentage: Discount percentage applied
        discount_amount: Discount amount in currency
        final_fare: Final fare after discount
        
    Returns:
        Dictionary with fare breakdown details
    """
    return {
        "base_fare": base_fare,
        "passenger_type": passenger_type,
        "passenger_label": get_passenger_label(passenger_type, discount_percentage),
        "discount_percentage": discount_percentage,
        "discount_amount": discount_amount,
        "final_fare": final_fare,
        "seat_required": requires_seat(passenger_type),
        "seat_status": "No Seat Required" if not requires_seat(passenger_type) else "Seat Allocated"
    }


# Made with Bob