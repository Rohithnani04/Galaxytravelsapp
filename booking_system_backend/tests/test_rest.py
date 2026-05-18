import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from models import Flight, Booking, SeatClass


def create_flight_and_class(db_session):
    """Create shared REST booking test data."""
    test_flight = Flight(
        origin="Earth",
        destination="Mars",
        departure_time="2099-01-01T09:00:00Z",
        arrival_time="2099-01-01T17:00:00Z",
        price=1000000,
        seats_available=5
    )
    db_session.add(test_flight)
    db_session.commit()

    seat_class = SeatClass(
        flight_id=test_flight.flight_id,
        class_type='economy',
        price=1000000,
        seats_available=3,
        total_seats=3
    )
    db_session.add(seat_class)
    db_session.commit()
    return test_flight, seat_class


class TestFlightsEndpoint:
    """Test /flights endpoint."""

    def test_get_flights_empty(self, client, db_session):
        """Test getting flights when database is empty."""
        response = client.get("/flights")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_flights_with_data(self, client, db_session):
        """Test getting flights with data."""
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=5
        ))
        db_session.commit()

        response = client.get("/flights")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["origin"] == "Earth"
        assert data[0]["destination"] == "Mars"


class TestRegisterEndpoint:
    """Test /register endpoint."""

    def test_register_success(self, client, db_session, sample_user_data):
        """Test successful user registration."""
        response = client.post("/register", json=sample_user_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == sample_user_data["name"]
        assert data["email"] == sample_user_data["email"]
        assert "user_id" in data

    def test_register_duplicate_email(self, client, db_session, sample_user_data):
        """Test registration with duplicate email."""
        client.post("/register", json=sample_user_data)
        response = client.post("/register", json=sample_user_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "EMAIL_EXISTS"


class TestUserEndpoint:
    """Test /user endpoint."""

    def test_get_user_success(self, client, db_session, sample_user_data):
        """Test successful user retrieval."""
        client.post("/register", json=sample_user_data)

        response = client.get(
            "/user",
            params={"name": sample_user_data["name"], "email": sample_user_data["email"]}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == sample_user_data["name"]

    def test_get_user_not_found(self, client, db_session):
        """Test user retrieval when not found."""
        response = client.get(
            "/user",
            params={"name": "NonExistent", "email": "none@example.com"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "USER_NOT_FOUND"


class TestBookEndpoint:
    """Test booking endpoints."""

    def test_book_flight_success(self, client, db_session, sample_user_data):
        """Test successful single-passenger flight booking."""
        user_response = client.post("/register", json=sample_user_data)
        user_id = user_response.json()["user_id"]
        flight, seat_class = create_flight_and_class(db_session)

        response = client.post("/book", json={
            "user_id": user_id,
            "name": sample_user_data["name"],
            "flight_id": flight.flight_id,
            "seat_class_id": seat_class.seat_class_id,
            "passenger_name": "Adult Passenger",
            "passenger_dob": "1990-01-01"
        })

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "confirmed"
        assert data["user_id"] == user_id
        assert data["passenger_type"] == "adult"
        assert data["total_passengers"] == 1
        assert data["seats_consumed"] == 1

    def test_book_flight_not_found(self, client, db_session, sample_user_data):
        """Test booking non-existent flight."""
        user_response = client.post("/register", json=sample_user_data)
        user_id = user_response.json()["user_id"]

        response = client.post("/book", json={
            "user_id": user_id,
            "name": sample_user_data["name"],
            "flight_id": 999,
            "seat_class_id": 1,
            "passenger_name": "Adult Passenger",
            "passenger_dob": "1990-01-01"
        })

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "FLIGHT_NOT_FOUND"

    def test_book_multi_passenger_success(self, client, db_session, sample_user_data):
        """Test successful adult plus infant multi-passenger booking."""
        user_response = client.post("/register", json=sample_user_data)
        user_id = user_response.json()["user_id"]
        flight, seat_class = create_flight_and_class(db_session)

        response = client.post("/bookings/multi-passenger", json={
            "user_id": user_id,
            "name": sample_user_data["name"],
            "flight_id": flight.flight_id,
            "seat_class_id": seat_class.seat_class_id,
            "passengers": [
                {"passenger_name": "Adult One", "passenger_dob": "1990-01-01"},
                {"passenger_name": "Baby One", "passenger_dob": "2024-06-01"}
            ]
        })

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "confirmed"
        assert data["total_passengers"] == 2
        assert data["seats_consumed"] == 1
        assert len(data["passengers"]) == 2
        assert {passenger["passenger_type"] for passenger in data["passengers"]} == {"adult", "infant"}

    def test_book_multi_passenger_ratio_fails(self, client, db_session, sample_user_data):
        """Test adult-infant ratio validation through REST."""
        user_response = client.post("/register", json=sample_user_data)
        user_id = user_response.json()["user_id"]
        flight, seat_class = create_flight_and_class(db_session)

        response = client.post("/bookings/multi-passenger", json={
            "user_id": user_id,
            "name": sample_user_data["name"],
            "flight_id": flight.flight_id,
            "seat_class_id": seat_class.seat_class_id,
            "passengers": [
                {"passenger_name": "Adult One", "passenger_dob": "1990-01-01"},
                {"passenger_name": "Baby One", "passenger_dob": "2024-06-01"},
                {"passenger_name": "Baby Two", "passenger_dob": "2024-05-01"}
            ]
        })

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "INFANT_ADULT_RATIO_EXCEEDED"


class TestBookingsEndpoint:
    """Test /bookings/{user_id} endpoint."""

    def test_get_bookings_success(self, client, db_session, sample_user_data):
        """Test getting user bookings."""
        user_response = client.post("/register", json=sample_user_data)
        user_id = user_response.json()["user_id"]
        flight, seat_class = create_flight_and_class(db_session)

        client.post("/book", json={
            "user_id": user_id,
            "name": sample_user_data["name"],
            "flight_id": flight.flight_id,
            "seat_class_id": seat_class.seat_class_id,
            "passenger_name": "Adult Passenger",
            "passenger_dob": "1990-01-01"
        })

        response = client.get(f"/bookings/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["status"] == "confirmed"

    def test_get_bookings_user_not_found(self, client, db_session):
        """Test getting bookings for missing user."""
        response = client.get("/bookings/999")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "USER_NOT_FOUND"


class TestCancelEndpoint:
    """Test /cancel/{booking_id} endpoint."""

    def test_cancel_booking_success(self, client, db_session, sample_user_data):
        """Test successful booking cancellation."""
        user_response = client.post("/register", json=sample_user_data)
        user_id = user_response.json()["user_id"]
        flight, seat_class = create_flight_and_class(db_session)

        booking_response = client.post("/book", json={
            "user_id": user_id,
            "name": sample_user_data["name"],
            "flight_id": flight.flight_id,
            "seat_class_id": seat_class.seat_class_id,
            "passenger_name": "Adult Passenger",
            "passenger_dob": "1990-01-01"
        })
        booking_id = booking_response.json()["booking_id"]

        response = client.post(f"/cancel/{booking_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "cancelled"

    def test_cancel_booking_not_found(self, client, db_session):
        """Test cancelling non-existent booking."""
        response = client.post("/cancel/999")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "BOOKING_NOT_FOUND"


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client, db_session):
        """Test health check returns OK."""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"status": "OK"}


# Made with Bob
