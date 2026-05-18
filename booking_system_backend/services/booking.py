from sqlalchemy.orm import Session
from datetime import datetime
from typing import Any, cast
from models import User, Flight, Booking, SeatClass, BookingPassenger
from schemas import BookingOut, ErrorResponse, MultiPassengerBookingOut
from fare_calculator import (
    calculate_age_from_dob,
    classify_passenger_type,
    calculate_fare,
    requires_seat,
    validate_passenger_data
)


def _validate_user(db: Session, user_id: int, name: str) -> User | ErrorResponse:
    """Validate booking user identity."""
    user = db.query(User).filter(User.user_id == user_id, User.name == name).first()
    if user:
        return user

    existing_user = db.query(User).filter(User.user_id == user_id).first()
    if existing_user:
        return ErrorResponse(
            error="Name mismatch",
            error_code="NAME_MISMATCH",
            details=f"User ID {user_id} exists but the name '{name}' does not match the registered name '{existing_user.name}'."
        )

    return ErrorResponse(
        error="User not found",
        error_code="USER_NOT_FOUND",
        details=f"User with ID {user_id} is not registered in our system."
    )


def _validate_flight_and_class(
    db: Session,
    flight_id: int,
    seat_class_id: int
) -> tuple[Flight | None, SeatClass | None, ErrorResponse | None]:
    """Validate flight and seat class."""
    flight = db.query(Flight).filter(Flight.flight_id == flight_id).first()
    if not flight:
        return None, None, ErrorResponse(
            error="Flight not found",
            error_code="FLIGHT_NOT_FOUND",
            details=f"The specified flight_id {flight_id} does not exist in our system."
        )

    seat_class = db.query(SeatClass).filter(
        SeatClass.seat_class_id == seat_class_id,
        SeatClass.flight_id == flight_id
    ).first()
    if not seat_class:
        return flight, None, ErrorResponse(
            error="Seat class not found",
            error_code="SEAT_CLASS_NOT_FOUND",
            details=f"The specified seat_class_id {seat_class_id} does not exist for flight {flight_id}."
        )

    return flight, seat_class, None


def _build_passenger_payload(passenger_name: str, passenger_dob: str, base_fare: int) -> dict[str, Any] | ErrorResponse:
    """Validate and calculate passenger fare payload."""
    try:
        age_years = calculate_age_from_dob(passenger_dob)
    except ValueError as e:
        return ErrorResponse(
            error="Invalid date of birth",
            error_code="INVALID_DOB",
            details=str(e)
        )

    if age_years < 0:
        return ErrorResponse(
            error="Invalid date of birth",
            error_code="INVALID_DOB",
            details="Date of birth cannot be in the future."
        )

    passenger_type = classify_passenger_type(age_years)
    is_valid, error_msg = validate_passenger_data(passenger_type, passenger_dob, passenger_name)
    if not is_valid:
        return ErrorResponse(
            error="Invalid passenger data",
            error_code="INVALID_PASSENGER_DATA",
            details=error_msg
        )

    seat_is_required = requires_seat(passenger_type)
    final_fare, discount_pct, discount_amt = calculate_fare(base_fare, passenger_type)

    return {
        "passenger_name": passenger_name.strip(),
        "passenger_type": passenger_type,
        "passenger_age": int(age_years),
        "passenger_dob": passenger_dob,
        "seat_required": 1 if seat_is_required else 0,
        "base_fare": base_fare,
        "discount_percentage": int(discount_pct),
        "discount_amount": discount_amt,
        "final_fare": final_fare
    }


def _validate_multi_passenger_payload(passengers: list[dict[str, Any]]) -> ErrorResponse | None:
    """Validate passenger count and infant-adult ratio."""
    if len(passengers) < 1:
        return ErrorResponse(
            error="Invalid passenger count",
            error_code="INVALID_PASSENGER_COUNT",
            details="At least one passenger is required."
        )

    if len(passengers) > 10:
        return ErrorResponse(
            error="Invalid passenger count",
            error_code="MAX_PASSENGERS_EXCEEDED",
            details="Maximum 10 passengers allowed per booking."
        )

    infant_count = sum(1 for passenger in passengers if passenger["passenger_type"] == "infant")
    adult_count = sum(1 for passenger in passengers if passenger["passenger_type"] == "adult")

    if infant_count > 0 and adult_count == 0:
        return ErrorResponse(
            error="Infant validation failed",
            error_code="INFANT_REQUIRES_ADULT",
            details="Infant passengers require at least one adult (12-59 years) in the booking."
        )

    if infant_count > adult_count:
        return ErrorResponse(
            error="Infant validation failed",
            error_code="INFANT_ADULT_RATIO_EXCEEDED",
            details=f"Cannot book {infant_count} infants with only {adult_count} adult(s). Maximum 1 infant per adult."
        )

    return None


def book_flight(
    db: Session,
    user_id: int,
    name: str,
    flight_id: int,
    seat_class_id: int,
    passenger_name: str,
    passenger_dob: str
) -> BookingOut | ErrorResponse:
    """Book a single passenger flight with infant-adult validation."""
    user = _validate_user(db, user_id, name)
    if isinstance(user, ErrorResponse):
        return user

    flight, seat_class, error = _validate_flight_and_class(db, flight_id, seat_class_id)
    if error:
        return error
    if flight is None or seat_class is None:
        return ErrorResponse(
            error="Booking validation failed",
            error_code="BOOKING_VALIDATION_FAILED",
            details="Flight or seat class validation returned no result."
        )

    seat_class_price = cast(int, seat_class.price)
    seat_class_available = cast(int, seat_class.seats_available)
    flight_available = cast(int, flight.seats_available)

    passenger_payload = _build_passenger_payload(passenger_name, passenger_dob, seat_class_price)
    if isinstance(passenger_payload, ErrorResponse):
        return passenger_payload

    validation_error = _validate_multi_passenger_payload([passenger_payload])
    if validation_error:
        return validation_error

    if passenger_payload["seat_required"] == 1 and seat_class_available < 1:
        return ErrorResponse(
            error="No seats available in this class",
            error_code="NO_SEATS_AVAILABLE",
            details=f"The {seat_class.class_type} class is fully booked. Please check other classes or flights."
        )

    if passenger_payload["seat_required"] == 1:
        seat_class.seats_available = cast(Any, seat_class_available - 1)
        flight.seats_available = cast(Any, flight_available - 1)

    booking = Booking(
        user_id=user_id,
        flight_id=flight_id,
        seat_class_id=seat_class_id,
        status="confirmed",
        booking_time=datetime.utcnow().isoformat(),
        total_passengers=1,
        total_fare=passenger_payload["final_fare"],
        seats_consumed=passenger_payload["seat_required"],
        **passenger_payload
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    return BookingOut.model_validate(booking)


def book_flight_multi_passenger(
    db: Session,
    user_id: int,
    name: str,
    flight_id: int,
    seat_class_id: int,
    passengers: list[dict]
) -> MultiPassengerBookingOut | ErrorResponse:
    """Book multiple passengers in a single transaction."""
    user = _validate_user(db, user_id, name)
    if isinstance(user, ErrorResponse):
        return user

    flight, seat_class, error = _validate_flight_and_class(db, flight_id, seat_class_id)
    if error:
        return error
    if flight is None or seat_class is None:
        return ErrorResponse(
            error="Booking validation failed",
            error_code="BOOKING_VALIDATION_FAILED",
            details="Flight or seat class validation returned no result."
        )

    seat_class_price = cast(int, seat_class.price)
    seat_class_available = cast(int, seat_class.seats_available)
    flight_available = cast(int, flight.seats_available)

    passenger_payloads: list[dict[str, Any]] = []
    for passenger in passengers:
        passenger_payload = _build_passenger_payload(
            passenger["passenger_name"],
            passenger["passenger_dob"],
            seat_class_price
        )
        if isinstance(passenger_payload, ErrorResponse):
            return passenger_payload
        passenger_payloads.append(passenger_payload)

    validation_error = _validate_multi_passenger_payload(passenger_payloads)
    if validation_error:
        return validation_error

    seats_required = sum(passenger["seat_required"] for passenger in passenger_payloads)
    if seat_class_available < seats_required:
        return ErrorResponse(
            error="No seats available in this class",
            error_code="NO_SEATS_AVAILABLE",
            details=f"The {seat_class.class_type} class has only {seat_class.seats_available} seat(s) available, but {seats_required} seat(s) are required."
        )

    seat_class.seats_available = cast(Any, seat_class_available - seats_required)
    flight.seats_available = cast(Any, flight_available - seats_required)

    booking = Booking(
        user_id=user_id,
        flight_id=flight_id,
        seat_class_id=seat_class_id,
        status="confirmed",
        booking_time=datetime.utcnow().isoformat(),
        total_passengers=len(passenger_payloads),
        total_fare=sum(passenger["final_fare"] for passenger in passenger_payloads),
        seats_consumed=seats_required,
        **passenger_payloads[0]
    )
    db.add(booking)
    db.flush()

    for passenger_payload in passenger_payloads:
        db.add(BookingPassenger(booking_id=booking.booking_id, **passenger_payload))

    db.commit()
    db.refresh(booking)

    return MultiPassengerBookingOut.model_validate(booking)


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
    
    if cast(str, booking.status) == "cancelled":
        return ErrorResponse(
            error="Booking already cancelled",
            error_code="ALREADY_CANCELLED",
            details=f"Booking {booking_id} has already been cancelled."
        )
    
    seats_to_restore = cast(int, booking.seats_consumed)
    if seats_to_restore > 0:
        seat_class = db.query(SeatClass).filter(
            SeatClass.seat_class_id == booking.seat_class_id
        ).first()
        flight = db.query(Flight).filter(
            Flight.flight_id == booking.flight_id
        ).first()
        
        if seat_class:
            seat_class.seats_available = cast(Any, cast(int, seat_class.seats_available) + seats_to_restore)
        if flight:
            flight.seats_available = cast(Any, cast(int, flight.seats_available) + seats_to_restore)
    
    booking.status = cast(Any, "cancelled")
    booking.cancellation_time = cast(Any, datetime.utcnow().isoformat())
    db.commit()
    db.refresh(booking)
    
    return BookingOut.model_validate(booking)


# Made with Bob
