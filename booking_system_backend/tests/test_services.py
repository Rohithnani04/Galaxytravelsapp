import pytest
import sys
from pathlib import Path
from typing import cast

sys.path.insert(0, str(Path(__file__).parent.parent))

from models import User, Flight, Booking, SeatClass
from schemas import ErrorResponse, UserOut, BookingOut, MultiPassengerBookingOut
from services import flight, user, booking


def create_user_flight_and_class(db_session):
    """Create shared booking test data."""
    test_user = User(name="Test User", email="test@example.com")
    test_flight = Flight(
        origin="Earth",
        destination="Mars",
        departure_time="2099-01-01T09:00:00Z",
        arrival_time="2099-01-01T17:00:00Z",
        price=1000000,
        seats_available=10
    )
    db_session.add(test_user)
    db_session.add(test_flight)
    db_session.commit()

    user_id = cast(int, test_user.user_id)
    flight_id = cast(int, test_flight.flight_id)

    economy_class = SeatClass(
        flight_id=flight_id,
        class_type='economy',
        price=1000000,
        seats_available=5,
        total_seats=5
    )
    db_session.add(economy_class)
    db_session.commit()
    return test_user, test_flight, economy_class


class TestFlightService:
    """Test flight service functions."""

    def test_list_flights_empty(self, db_session):
        """Test listing flights when database is empty."""
        result = flight.list_flights(db_session)
        assert result == []

    def test_list_flights_with_data(self, db_session):
        """Test listing flights with seat classes."""
        test_flight = Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=10
        )
        db_session.add(test_flight)
        db_session.commit()

        seat_classes = [
            SeatClass(
                flight_id=test_flight.flight_id,
                class_type='economy',
                price=1000000,
                seats_available=5,
                total_seats=5
            ),
            SeatClass(
                flight_id=test_flight.flight_id,
                class_type='business',
                price=1500000,
                seats_available=3,
                total_seats=3
            ),
            SeatClass(
                flight_id=test_flight.flight_id,
                class_type='galaxium',
                price=3000000,
                seats_available=2,
                total_seats=2
            )
        ]
        db_session.add_all(seat_classes)
        db_session.commit()

        result = flight.list_flights(db_session)
        assert len(result) == 1
        assert result[0].origin == "Earth"
        assert result[0].destination == "Mars"
        assert len(result[0].seat_classes) == 3
        class_types = {sc.class_type for sc in result[0].seat_classes}
        assert class_types == {'economy', 'business', 'galaxium'}


class TestUserService:
    """Test user service functions."""

    def test_register_user_success(self, db_session):
        """Test successful user registration."""
        result = user.register_user(db_session, "Test User", "test@example.com")
        assert not isinstance(result, ErrorResponse)
        typed_result = cast(UserOut, result)
        assert typed_result.name == "Test User"
        assert typed_result.email == "test@example.com"
        assert typed_result.user_id > 0

    def test_register_user_duplicate_email(self, db_session):
        """Test registration with duplicate email."""
        user.register_user(db_session, "User 1", "test@example.com")
        result = user.register_user(db_session, "User 2", "test@example.com")
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "EMAIL_EXISTS"

    def test_get_user_success(self, db_session):
        """Test successful user retrieval."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.commit()

        result = user.get_user(db_session, "Test User", "test@example.com")
        assert not isinstance(result, ErrorResponse)
        typed_result = cast(UserOut, result)
        assert typed_result.name == "Test User"
        assert typed_result.email == "test@example.com"

    def test_get_user_not_found(self, db_session):
        """Test user retrieval when not found."""
        result = user.get_user(db_session, "NonExistent", "none@example.com")
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "USER_NOT_FOUND"


class TestBookingService:
    """Test booking service functions."""

    def test_book_flight_success(self, db_session):
        """Test successful single-passenger flight booking."""
        test_user, test_flight, economy_class = create_user_flight_and_class(db_session)

        result = booking.book_flight(
            db_session,
            cast(int, test_user.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            "Adult Passenger",
            "1990-01-01"
        )

        assert not isinstance(result, ErrorResponse)
        typed_result = cast(BookingOut, result)
        assert typed_result.status == "confirmed"
        assert typed_result.user_id == cast(int, test_user.user_id)
        assert typed_result.flight_id == cast(int, test_flight.flight_id)
        assert typed_result.seat_class_id == cast(int, economy_class.seat_class_id)
        assert typed_result.passenger_name == "Adult Passenger"
        assert typed_result.passenger_type == "adult"
        assert typed_result.total_passengers == 1
        assert typed_result.total_fare == typed_result.final_fare
        assert typed_result.seats_consumed == 1

        db_session.refresh(test_flight)
        db_session.refresh(economy_class)
        assert cast(int, test_flight.seats_available) == 9
        assert cast(int, economy_class.seats_available) == 4

    def test_book_flight_infant_without_adult_fails(self, db_session):
        """Test single infant booking is rejected."""
        test_user, test_flight, economy_class = create_user_flight_and_class(db_session)

        result = booking.book_flight(
            db_session,
            cast(int, test_user.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            "Baby Passenger",
            "2024-06-01"
        )

        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INFANT_REQUIRES_ADULT"

    def test_book_flight_multi_passenger_success(self, db_session):
        """Test successful multi-passenger booking."""
        test_user, test_flight, economy_class = create_user_flight_and_class(db_session)

        result = booking.book_flight_multi_passenger(
            db_session,
            cast(int, test_user.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            [
                {"passenger_name": "Adult One", "passenger_dob": "1990-01-01"},
                {"passenger_name": "Baby One", "passenger_dob": "2024-06-01"}
            ]
        )

        assert not isinstance(result, ErrorResponse)
        typed_result = cast(MultiPassengerBookingOut, result)
        assert typed_result.status == "confirmed"
        assert typed_result.total_passengers == 2
        assert typed_result.seats_consumed == 1
        assert len(typed_result.passengers) == 2
        assert {passenger.passenger_type for passenger in typed_result.passengers} == {"adult", "infant"}

        db_session.refresh(test_flight)
        db_session.refresh(economy_class)
        assert cast(int, test_flight.seats_available) == 9
        assert cast(int, economy_class.seats_available) == 4

    def test_book_flight_multi_passenger_ratio_fails(self, db_session):
        """Test infant-to-adult ratio validation."""
        test_user, test_flight, economy_class = create_user_flight_and_class(db_session)

        result = booking.book_flight_multi_passenger(
            db_session,
            cast(int, test_user.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            [
                {"passenger_name": "Adult One", "passenger_dob": "1990-01-01"},
                {"passenger_name": "Baby One", "passenger_dob": "2024-06-01"},
                {"passenger_name": "Baby Two", "passenger_dob": "2024-05-01"}
            ]
        )

        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INFANT_ADULT_RATIO_EXCEEDED"

    def test_book_flight_multi_passenger_max_count_fails(self, db_session):
        """Test maximum passenger count validation."""
        test_user, test_flight, economy_class = create_user_flight_and_class(db_session)
        passengers = [
            {"passenger_name": f"Passenger {index}", "passenger_dob": "1990-01-01"}
            for index in range(11)
        ]

        result = booking.book_flight_multi_passenger(
            db_session,
            cast(int, test_user.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            passengers
        )

        assert isinstance(result, ErrorResponse)
        assert result.error_code == "MAX_PASSENGERS_EXCEEDED"

    def test_book_flight_not_found(self, db_session):
        """Test booking non-existent flight."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.commit()
        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            cast(int, user_obj.user_id),
            "Test User",
            999,
            999,
            "Adult Passenger",
            "1990-01-01"
        )
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "FLIGHT_NOT_FOUND"

    def test_book_flight_seat_class_not_found(self, db_session):
        """Test booking with non-existent seat class."""
        db_session.add(User(name="Test User", email="test@example.com"))
        test_flight = Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=10
        )
        db_session.add(test_flight)
        db_session.commit()
        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            cast(int, user_obj.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            999,
            "Adult Passenger",
            "1990-01-01"
        )
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "SEAT_CLASS_NOT_FOUND"

    def test_book_flight_no_seats(self, db_session):
        """Test booking when no seats available in class."""
        db_session.add(User(name="Test User", email="test@example.com"))
        test_flight = Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=10
        )
        db_session.add(test_flight)
        db_session.commit()

        economy_class = SeatClass(
            flight_id=test_flight.flight_id,
            class_type='economy',
            price=1000000,
            seats_available=0,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()
        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            cast(int, user_obj.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            "Adult Passenger",
            "1990-01-01"
        )
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "NO_SEATS_AVAILABLE"

    def test_book_flight_user_not_found(self, db_session):
        """Test booking with non-existent user."""
        test_flight = Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=10
        )
        db_session.add(test_flight)
        db_session.commit()

        economy_class = SeatClass(
            flight_id=test_flight.flight_id,
            class_type='economy',
            price=1000000,
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        result = booking.book_flight(
            db_session,
            999,
            "Fake User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            "Adult Passenger",
            "1990-01-01"
        )
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "USER_NOT_FOUND"

    def test_book_flight_name_mismatch(self, db_session):
        """Test booking with wrong name for user ID."""
        db_session.add(User(name="Real Name", email="test@example.com"))
        test_flight = Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=10
        )
        db_session.add(test_flight)
        db_session.commit()

        economy_class = SeatClass(
            flight_id=test_flight.flight_id,
            class_type='economy',
            price=1000000,
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()
        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            cast(int, user_obj.user_id),
            "Wrong Name",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            "Adult Passenger",
            "1990-01-01"
        )
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "NAME_MISMATCH"

    def test_cancel_booking_success(self, db_session):
        """Test successful booking cancellation."""
        test_user, test_flight, economy_class = create_user_flight_and_class(db_session)

        booking_result = booking.book_flight(
            db_session,
            cast(int, test_user.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            "Adult Passenger",
            "1990-01-01"
        )
        assert not isinstance(booking_result, ErrorResponse)

        result = booking.cancel_booking(db_session, booking_result.booking_id)
        assert not isinstance(result, ErrorResponse)
        typed_result = cast(BookingOut, result)
        assert typed_result.status == "cancelled"

        db_session.refresh(test_flight)
        db_session.refresh(economy_class)
        assert cast(int, test_flight.seats_available) == 10
        assert cast(int, economy_class.seats_available) == 5

    def test_cancel_booking_not_found(self, db_session):
        """Test cancelling non-existent booking."""
        result = booking.cancel_booking(db_session, 999)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "BOOKING_NOT_FOUND"

    def test_cancel_booking_already_cancelled(self, db_session):
        """Test cancelling already cancelled booking."""
        test_user, test_flight, economy_class = create_user_flight_and_class(db_session)

        booking_result = booking.book_flight(
            db_session,
            cast(int, test_user.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            "Adult Passenger",
            "1990-01-01"
        )
        assert not isinstance(booking_result, ErrorResponse)
        booking.cancel_booking(db_session, booking_result.booking_id)

        result = booking.cancel_booking(db_session, booking_result.booking_id)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "ALREADY_CANCELLED"

    def test_get_user_bookings_success(self, db_session):
        """Test getting user bookings."""
        test_user, test_flight, economy_class = create_user_flight_and_class(db_session)

        booking.book_flight(
            db_session,
            cast(int, test_user.user_id),
            "Test User",
            cast(int, test_flight.flight_id),
            cast(int, economy_class.seat_class_id),
            "Adult Passenger",
            "1990-01-01"
        )

        result = booking.get_user_bookings(db_session, cast(int, test_user.user_id))
        assert not isinstance(result, ErrorResponse)
        typed_result = cast(list[BookingOut], result)
        assert len(typed_result) == 1
        assert typed_result[0].status == "confirmed"
        assert typed_result[0].seat_class_id == cast(int, economy_class.seat_class_id)

    def test_get_user_bookings_user_not_found(self, db_session):
        """Test getting bookings for missing user."""
        result = booking.get_user_bookings(db_session, 999)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "USER_NOT_FOUND"


# Made with Bob
