from pydantic import BaseModel, EmailStr
from typing import Optional, List


class SeatClassOut(BaseModel):
    seat_class_id: int
    flight_id: int
    class_type: str
    price: int
    seats_available: int
    total_seats: int

    class Config:
        from_attributes = True


class FlightOut(BaseModel):
    flight_id: int
    origin: str
    destination: str
    departure_time: str
    arrival_time: str
    price: int
    seats_available: int
    seat_classes: List[SeatClassOut] = []

    class Config:
        from_attributes = True


class BookingRequest(BaseModel):
    user_id: int
    name: str  # User's name for validation
    flight_id: int
    seat_class_id: int
    # Passenger metadata (all required for age-based fare system)
    passenger_name: str
    passenger_dob: str  # ISO format YYYY-MM-DD (mandatory)


class BookingOut(BaseModel):
    booking_id: int
    user_id: int
    flight_id: int
    seat_class_id: int
    status: str
    booking_time: str
    cancellation_time: Optional[str] = None  # ISO timestamp when booking was cancelled
    # Passenger metadata
    passenger_name: str
    passenger_type: str  # "infant", "child", "kids", "adult", "senior"
    passenger_age: int
    passenger_dob: str
    seat_required: int  # 1=Yes, 0=No
    # Fare breakdown
    base_fare: int
    discount_percentage: int
    discount_amount: int
    final_fare: int

    class Config:
        from_attributes = True


class UserRegistration(BaseModel):
    name: str
    email: EmailStr


class UserOut(BaseModel):
    user_id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    error_code: str
    details: Optional[str] = None

# Made with Bob
