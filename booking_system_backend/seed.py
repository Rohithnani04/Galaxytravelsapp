from models import Base, User, Flight, Booking, SeatClass
from db import engine, SessionLocal
from datetime import datetime, timedelta, UTC
from fare_calculator import calculate_age_from_dob, classify_passenger_type, calculate_fare
import random

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    # Clear existing data
    db.query(Booking).delete()
    db.query(SeatClass).delete()
    db.query(User).delete()
    db.query(Flight).delete()
    db.commit()
    # Add demo users
    users = [
        User(name="Alice", email="alice@example.com"),
        User(name="Bob", email="bob@example.com"),
        User(name="Charlie", email="charlie@galaxium.com"),
        User(name="Diana", email="diana@moonmail.com"),
        User(name="Eve", email="eve@marsmail.com"),
        User(name="Frank", email="frank@venusmail.com"),
        User(name="Grace", email="grace@jupiter.com"),
        User(name="Heidi", email="heidi@europa.com"),
        User(name="Ivan", email="ivan@asteroidbelt.com"),
        User(name="Judy", email="judy@pluto.com"),
    ]
    db.add_all(users)
    db.commit()
    # Add demo flights
    flights = [
        Flight(origin="Earth", destination="Mars", departure_time="2099-01-01T09:00:00Z", arrival_time="2099-01-01T17:00:00Z", price=1000000, seats_available=5),
        Flight(origin="Earth", destination="Moon", departure_time="2099-01-02T10:00:00Z", arrival_time="2099-01-02T14:00:00Z", price=500000, seats_available=3),
        Flight(origin="Mars", destination="Earth", departure_time="2099-01-03T12:00:00Z", arrival_time="2099-01-03T20:00:00Z", price=950000, seats_available=7),
        Flight(origin="Venus", destination="Earth", departure_time="2099-01-04T08:00:00Z", arrival_time="2099-01-04T18:00:00Z", price=1200000, seats_available=2),
        Flight(origin="Jupiter", destination="Europa", departure_time="2099-01-05T15:00:00Z", arrival_time="2099-01-05T19:00:00Z", price=2000000, seats_available=1),
        Flight(origin="Earth", destination="Venus", departure_time="2099-01-06T07:00:00Z", arrival_time="2099-01-06T15:00:00Z", price=1100000, seats_available=4),
        Flight(origin="Moon", destination="Mars", departure_time="2099-01-07T11:00:00Z", arrival_time="2099-01-07T19:00:00Z", price=800000, seats_available=6),
        Flight(origin="Mars", destination="Jupiter", departure_time="2099-01-08T13:00:00Z", arrival_time="2099-01-08T23:00:00Z", price=2500000, seats_available=2),
        Flight(origin="Europa", destination="Earth", departure_time="2099-01-09T09:00:00Z", arrival_time="2099-01-09T21:00:00Z", price=3000000, seats_available=3),
        Flight(origin="Earth", destination="Pluto", departure_time="2099-01-10T06:00:00Z", arrival_time="2099-01-11T06:00:00Z", price=5000000, seats_available=1),
    ]
    db.add_all(flights)
    db.commit()
    
    # Create seat classes for each flight
    seat_classes = []
    for flight in db.query(Flight).all():
        # Calculate seat distribution (50/35/15%)
        total_seats = flight.seats_available
        economy_seats = int(total_seats * 0.50)
        business_seats = int(total_seats * 0.35)
        galaxium_seats = total_seats - economy_seats - business_seats  # Remainder
        
        # Use existing price as Economy baseline
        economy_price = flight.price
        business_price = int(economy_price * 1.5)
        galaxium_price = int(economy_price * 3)
        
        # Create seat class entries
        seat_classes.extend([
            SeatClass(
                flight_id=flight.flight_id,
                class_type='economy',
                price=economy_price,
                seats_available=economy_seats,
                total_seats=economy_seats
            ),
            SeatClass(
                flight_id=flight.flight_id,
                class_type='business',
                price=business_price,
                seats_available=business_seats,
                total_seats=business_seats
            ),
            SeatClass(
                flight_id=flight.flight_id,
                class_type='galaxium',
                price=galaxium_price,
                seats_available=galaxium_seats,
                total_seats=galaxium_seats
            )
        ])
    
    db.add_all(seat_classes)
    db.commit()
    
    # Add demo bookings with diverse passenger types
    users_list = db.query(User).all()
    all_seat_classes = db.query(SeatClass).all()
    statuses = ["confirmed", "cancelled", "completed"]
    bookings = []
    now = datetime.now(UTC)
    
    # Passenger names and age ranges for diversity
    passenger_data = [
        ("Baby Emma", 0, 3),      # Infant
        ("Baby Liam", 0, 3),      # Infant
        ("Child Olivia", 4, 8),   # Child
        ("Child Noah", 4, 8),     # Child
        ("Kid Ava", 8, 12),       # Kids
        ("Kid Mason", 8, 12),     # Kids
        ("Adult Sophia", 12, 60), # Adult
        ("Adult James", 12, 60),  # Adult
        ("Senior William", 60, 80), # Senior
        ("Senior Isabella", 60, 80), # Senior
    ]
    
    for i in range(30):
        user = random.choice(users_list)
        seat_class = random.choice(all_seat_classes)
        status = random.choice(statuses)
        booking_time = (now - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))).isoformat()
        
        # Select passenger type and generate appropriate data
        passenger_name, min_age, max_age = random.choice(passenger_data)
        age_years = random.randint(min_age, max_age)
        
        # Calculate DOB from age
        dob = (now - timedelta(days=int(age_years * 365.25))).date().isoformat()
        
        # Classify passenger type and calculate fare
        passenger_type = classify_passenger_type(age_years)
        base_fare = seat_class.price
        final_fare, discount_pct, discount_amt = calculate_fare(base_fare, passenger_type)
        seat_required = 0 if passenger_type == "infant" else 1
        
        bookings.append(Booking(
            user_id=user.user_id,
            flight_id=seat_class.flight_id,
            seat_class_id=seat_class.seat_class_id,
            status=status,
            booking_time=booking_time,
            cancellation_time=None,  # Will be set when booking is cancelled
            total_passengers=1,  # Single passenger booking
            total_fare=final_fare,  # Total fare equals final fare for single passenger
            seats_consumed=seat_required,  # Seats consumed (0 for infants, 1 for others)
            passenger_name=passenger_name,
            passenger_type=passenger_type,
            passenger_age=age_years,
            passenger_dob=dob,
            seat_required=seat_required,
            base_fare=base_fare,
            discount_percentage=int(discount_pct),
            discount_amount=discount_amt,
            final_fare=final_fare
        ))
    
    db.add_all(bookings)
    db.commit()
    db.close()
    print("Database seeded with age-based fare system demo data!")

if __name__ == "__main__":
    seed()

# Made with Bob