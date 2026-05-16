import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from models import User, Flight, Booking, SeatClass
from schemas import ErrorResponse
from services import flight, user, booking


class TestFlightService:
    """Test flight service functions."""

    def test_list_flights_empty(self, db_session):
        """Test listing flights when database is empty."""
        result = flight.list_flights(db_session)
        assert result == []

    def test_list_flights_with_data(self, db_session):
        """Test listing flights with seat classes."""
        # Add flight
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

        # Add seat classes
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
        
        # Verify all three class types exist (order may vary)
        class_types = {sc.class_type for sc in result[0].seat_classes}
        assert class_types == {'economy', 'business', 'galaxium'}


class TestUserService:
    """Test user service functions."""

    def test_register_user_success(self, db_session):
        """Test successful user registration."""
        result = user.register_user(db_session, "Test User", "test@example.com")
        assert result.name == "Test User"
        assert result.email == "test@example.com"
        assert result.user_id > 0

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
        assert result.name == "Test User"
        assert result.email == "test@example.com"

    def test_get_user_not_found(self, db_session):
        """Test user retrieval when not found."""
        result = user.get_user(db_session, "NonExistent", "none@example.com")
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "USER_NOT_FOUND"


class TestBookingService:
    """Test booking service functions."""

    def test_book_flight_success(self, db_session):
        """Test successful flight booking with seat class."""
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

        # Add seat class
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

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", test_flight.flight_id, economy_class.seat_class_id)
        assert result.status == "booked"
        assert result.user_id == user_obj.user_id
        assert result.flight_id == test_flight.flight_id
        assert result.seat_class_id == economy_class.seat_class_id

        # Verify seats were decremented
        db_session.refresh(test_flight)
        db_session.refresh(economy_class)
        assert test_flight.seats_available == 9
        assert economy_class.seats_available == 4

    def test_book_flight_not_found(self, db_session):
        """Test booking non-existent flight."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.commit()
        user_obj = db_session.query(User).first()

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", 999, 999)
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

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", test_flight.flight_id, 999)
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

        # Add seat class with no seats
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

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", test_flight.flight_id, economy_class.seat_class_id)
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

        result = booking.book_flight(db_session, 999, "Fake User", test_flight.flight_id, economy_class.seat_class_id)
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

        result = booking.book_flight(db_session, user_obj.user_id, "Wrong Name", test_flight.flight_id, economy_class.seat_class_id)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "NAME_MISMATCH"

    def test_cancel_booking_success(self, db_session):
        """Test successful booking cancellation."""
        db_session.add(User(name="Test User", email="test@example.com"))
        test_flight = Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=9
        )
        db_session.add(test_flight)
        db_session.commit()

        economy_class = SeatClass(
            flight_id=test_flight.flight_id,
            class_type='economy',
            price=1000000,
            seats_available=4,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        db_session.add(Booking(
            user_id=user_obj.user_id,
            flight_id=test_flight.flight_id,
            seat_class_id=economy_class.seat_class_id,
            status="booked",
            booking_time="2099-01-01T10:00:00Z"
        ))
        db_session.commit()

        booking_obj = db_session.query(Booking).first()
        result = booking.cancel_booking(db_session, booking_obj.booking_id)

        assert result.status == "cancelled"

        # Verify seats were restored
        db_session.refresh(test_flight)
        db_session.refresh(economy_class)
        assert test_flight.seats_available == 10
        assert economy_class.seats_available == 5

    def test_cancel_booking_not_found(self, db_session):
        """Test cancelling non-existent booking."""
        result = booking.cancel_booking(db_session, 999)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "BOOKING_NOT_FOUND"

    def test_cancel_booking_already_cancelled(self, db_session):
        """Test cancelling already cancelled booking."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        db_session.add(Booking(
            user_id=user_obj.user_id,
            flight_id=test_flight.flight_id,
            seat_class_id=economy_class.seat_class_id,
            status="cancelled",
            booking_time="2099-01-01T10:00:00Z"
        ))
        db_session.commit()

        booking_obj = db_session.query(Booking).first()
        result = booking.cancel_booking(db_session, booking_obj.booking_id)

        assert isinstance(result, ErrorResponse)
        assert result.error_code == "ALREADY_CANCELLED"

    def test_get_bookings_success(self, db_session):
        """Test getting user bookings."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        db_session.add(Booking(
            user_id=user_obj.user_id,
            flight_id=test_flight.flight_id,
            seat_class_id=economy_class.seat_class_id,
            status="booked",
            booking_time="2099-01-01T10:00:00Z"
        ))
        db_session.commit()

        result = booking.get_bookings(db_session, user_obj.user_id)
        assert len(result) == 1
        assert result[0].status == "booked"
        assert result[0].seat_class_id == economy_class.seat_class_id

    def test_get_bookings_empty(self, db_session):
        """Test getting bookings when user has none."""
        result = booking.get_bookings(db_session, 999)
        assert result == []

class TestInfantBooking:
    """Test infant booking functionality."""

    def test_book_flight_with_infant_success(self, db_session):
        """Test successful flight booking with infant."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session, 
            user_obj.user_id, 
            "Test User", 
            test_flight.flight_id, 
            economy_class.seat_class_id,
            infant_count=1,
            infant_name="Baby Test",
            infant_date_of_birth="2024-06-01"
        )
        
        assert result.status == "booked"
        assert result.infant_count == 1
        assert result.infant_name == "Baby Test"
        assert result.infant_date_of_birth == "2024-06-01"
        assert result.infant_fare == 100000  # 10% of 1000000

        # Verify only adult seat was decremented, not infant
        db_session.refresh(test_flight)
        db_session.refresh(economy_class)
        assert test_flight.seats_available == 9
        assert economy_class.seats_available == 4

    def test_book_flight_infant_too_old(self, db_session):
        """Test booking with infant over 2 years old."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            user_obj.user_id,
            "Test User",
            test_flight.flight_id,
            economy_class.seat_class_id,
            infant_count=1,
            infant_name="Old Child",
            infant_date_of_birth="2020-01-01"  # Over 2 years old
        )
        
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INFANT_AGE_EXCEEDED"

    def test_book_flight_multiple_infants(self, db_session):
        """Test booking with more than 1 infant per adult."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            user_obj.user_id,
            "Test User",
            test_flight.flight_id,
            economy_class.seat_class_id,
            infant_count=2,  # More than 1 infant
            infant_name="Twin Baby",
            infant_date_of_birth="2024-06-01"
        )
        
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INVALID_INFANT_COUNT"

    def test_book_flight_infant_missing_name(self, db_session):
        """Test booking with infant but missing name."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            user_obj.user_id,
            "Test User",
            test_flight.flight_id,
            economy_class.seat_class_id,
            infant_count=1,
            infant_name=None,  # Missing name
            infant_date_of_birth="2024-06-01"
        )
        
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INFANT_NAME_REQUIRED"

    def test_book_flight_infant_missing_dob(self, db_session):
        """Test booking with infant but missing date of birth."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            user_obj.user_id,
            "Test User",
            test_flight.flight_id,
            economy_class.seat_class_id,
            infant_count=1,
            infant_name="Baby Test",
            infant_date_of_birth=None  # Missing DOB
        )
        
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INFANT_DOB_REQUIRED"

    def test_book_flight_infant_invalid_date_format(self, db_session):
        """Test booking with infant but invalid date format."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            user_obj.user_id,
            "Test User",
            test_flight.flight_id,
            economy_class.seat_class_id,
            infant_count=1,
            infant_name="Baby Test",
            infant_date_of_birth="invalid-date"  # Invalid format
        )
        
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INVALID_DATE_FORMAT"

    def test_book_flight_infant_future_dob(self, db_session):
        """Test booking with infant date of birth in future."""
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
            seats_available=5,
            total_seats=5
        )
        db_session.add(economy_class)
        db_session.commit()

        user_obj = db_session.query(User).first()

        result = booking.book_flight(
            db_session,
            user_obj.user_id,
            "Test User",
            test_flight.flight_id,
            economy_class.seat_class_id,
            infant_count=1,
            infant_name="Baby Test",
            infant_date_of_birth="2099-01-01"  # Future date
        )
        
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INVALID_DOB"


# Made with Bob
