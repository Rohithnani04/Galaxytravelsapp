from sqlalchemy.orm import Session
from datetime import datetime
from models import User, Flight, Booking, SeatClass
from schemas import BookingOut, ErrorResponse
from fare_calculator import (
    calculate_age_from_dob,
    classify_passenger_type,
    calculate_fare,
    requires_seat,
    validate_passenger_data,
    get_passenger_label,
    validate_infant_with_adult,
    get_fare_breakdown_summary
)


def book_flight(
    db: Session,
    user_id: int,
    name: str,
    flight_id: int,
    seat_class_id: int,
    passenger_name: str,
    passenger_dob: str
) -> BookingOut | ErrorResponse:
    """
    Book a seat on a specific flight with age-based fare calculation.
    
    Args:
        db: Database session
        user_id: ID of the user making the booking
        name: Name of the user (for validation)
        flight_id: ID of the flight to book
        seat_class_id: ID of the seat class to book
        passenger_name: Name of the passenger traveling
        passenger_dob: Date of birth of passenger in ISO format (YYYY-MM-DD)
        
    Returns:
        BookingOut on success, ErrorResponse on failure
    """
    
    # Step 1: Calculate passenger age and classify type
    try:
        age_years = calculate_age_from_dob(passenger_dob)
    except ValueError as e:
        return ErrorResponse(
            error="Invalid date of birth",
            error_code="INVALID_DOB",
            details=str(e)
        )
    
    # Check age is not negative (future date)
    if age_years < 0:
        return ErrorResponse(
            error="Invalid date of birth",
            error_code="INVALID_DOB",
            details="Date of birth cannot be in the future."
        )
    
    # Classify passenger type based on age
    passenger_type = classify_passenger_type(age_years)
    passenger_age_int = int(age_years)
    
    # Step 2: Validate passenger data
    is_valid, error_msg = validate_passenger_data(passenger_type, passenger_dob, passenger_name)
    if not is_valid:
        return ErrorResponse(
            error="Invalid passenger data",
            error_code="INVALID_PASSENGER_DATA",
            details=error_msg
        )
    
    # Step 3: Check if flight exists
    flight = db.query(Flight).filter(Flight.flight_id == flight_id).first()
    if not flight:
        return ErrorResponse(
            error="Flight not found",
            error_code="FLIGHT_NOT_FOUND",
            details=f"The specified flight_id {flight_id} does not exist in our system."
        )
    
    # Step 4: Check if seat class exists and belongs to this flight
    seat_class = db.query(SeatClass).filter(
        SeatClass.seat_class_id == seat_class_id,
        SeatClass.flight_id == flight_id
    ).first()
    if not seat_class:
        return ErrorResponse(
            error="Seat class not found",
            error_code="SEAT_CLASS_NOT_FOUND",
            details=f"The specified seat_class_id {seat_class_id} does not exist for flight {flight_id}."
        )
    
    # Step 5: Check if seat is required and available
    seat_is_required = requires_seat(passenger_type)
    
    if seat_is_required:
        # Check if seats are available in this class
        if seat_class.seats_available < 1:
            return ErrorResponse(
                error="No seats available in this class",
                error_code="NO_SEATS_AVAILABLE",
                details=f"The {seat_class.class_type} class is fully booked. Please check other classes or flights."
            )
    
    # Step 6: Validate user exists and name matches
    user = db.query(User).filter(User.user_id == user_id, User.name == name).first()
    if not user:
        existing_user = db.query(User).filter(User.user_id == user_id).first()
        if existing_user:
            return ErrorResponse(
                error="Name mismatch",
                error_code="NAME_MISMATCH",
                details=f"User ID {user_id} exists but the name '{name}' does not match the registered name '{existing_user.name}'."
            )
        else:
            return ErrorResponse(
                error="User not found",
                error_code="USER_NOT_FOUND",
                details=f"User with ID {user_id} is not registered in our system."
            )
    
    # Step 7: Validate infant-adult dependency
    if passenger_type == "infant":
        # Check if there's at least one adult in the booking
        # For single passenger bookings, we assume the user making the booking is the adult
        # In multi-passenger scenarios, this would check all passengers in the booking
        has_adult = True  # Assume user making booking is adult for now
        
        is_valid, error_msg = validate_infant_with_adult(passenger_type, has_adult)
        if not is_valid:
            return ErrorResponse(
                error="Infant validation failed",
                error_code="INFANT_REQUIRES_ADULT",
                details=error_msg
            )
    
    # Step 8: Calculate fare based on passenger type
    base_fare = seat_class.price
    final_fare, discount_pct, discount_amt = calculate_fare(base_fare, passenger_type)
    
    # Step 9: Decrement seat count if seat is required
    if seat_is_required:
        seat_class.seats_available -= 1
        flight.seats_available -= 1
    
    # Step 10: Create booking record
    booking = Booking(
        user_id=user_id,
        flight_id=flight_id,
        seat_class_id=seat_class_id,
        status="confirmed",
        booking_time=datetime.utcnow().isoformat(),
        passenger_name=passenger_name,
        passenger_type=passenger_type,
        passenger_age=passenger_age_int,
        passenger_dob=passenger_dob,
        seat_required=1 if seat_is_required else 0,
        base_fare=base_fare,
        discount_percentage=int(discount_pct),
        discount_amount=discount_amt,
        final_fare=final_fare
    )
    
    db.add(booking)
    db.commit()
    db.refresh(booking)
    
    return BookingOut.model_validate(booking)


def get_user_bookings(db: Session, user_id: int) -> list[BookingOut] | ErrorResponse:
    """Get all bookings for a specific user."""
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        return ErrorResponse(
            error="User not found",
            error_code="USER_NOT_FOUND",
            details=f"User with ID {user_id} does not exist."
        )
    
    bookings = db.query(Booking).filter(Booking.user_id == user_id).all()
    return [BookingOut.model_validate(b) for b in bookings]


def cancel_booking(db: Session, booking_id: int) -> BookingOut | ErrorResponse:
    """Cancel a booking and restore seat availability."""
    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    if not booking:
        return ErrorResponse(
            error="Booking not found",
            error_code="BOOKING_NOT_FOUND",
            details=f"Booking with ID {booking_id} does not exist."
        )
    
    if booking.status == "cancelled":
        return ErrorResponse(
            error="Booking already cancelled",
            error_code="ALREADY_CANCELLED",
            details=f"Booking {booking_id} has already been cancelled."
        )
    
    # Restore seat availability if seat was allocated
    if booking.seat_required == 1:
        seat_class = db.query(SeatClass).filter(
            SeatClass.seat_class_id == booking.seat_class_id
        ).first()
        flight = db.query(Flight).filter(
            Flight.flight_id == booking.flight_id
        ).first()
        
        if seat_class:
            seat_class.seats_available += 1
        if flight:
            flight.seats_available += 1
    
    # Update booking status and record cancellation time
    booking.status = "cancelled"
    booking.cancellation_time = datetime.utcnow().isoformat()
    db.commit()
    db.refresh(booking)
    
    return BookingOut.model_validate(booking)


# Made with Bob
