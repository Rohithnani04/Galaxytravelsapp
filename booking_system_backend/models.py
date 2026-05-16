from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)

class Flight(Base):
    __tablename__ = 'flights'
    flight_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    origin = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    departure_time = Column(String, nullable=False)
    arrival_time = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    seats_available = Column(Integer, nullable=False)

class SeatClass(Base):
    __tablename__ = 'seat_classes'
    seat_class_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    flight_id = Column(Integer, ForeignKey('flights.flight_id'), nullable=False)
    class_type = Column(String, nullable=False)  # 'economy', 'business', 'galaxium'
    price = Column(Integer, nullable=False)
    seats_available = Column(Integer, nullable=False)
    total_seats = Column(Integer, nullable=False)
    
    __table_args__ = (
        UniqueConstraint('flight_id', 'class_type', name='uix_flight_class'),
    )

class Booking(Base):
    __tablename__ = 'bookings'
    booking_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    flight_id = Column(Integer, ForeignKey('flights.flight_id'), nullable=False)
    seat_class_id = Column(Integer, ForeignKey('seat_classes.seat_class_id'), nullable=False)
    status = Column(String, nullable=False)
    booking_time = Column(String, nullable=False)
    cancellation_time = Column(String, nullable=True)  # ISO timestamp when booking was cancelled
    
    # Passenger metadata fields (age-based fare system)
    passenger_name = Column(String, nullable=False)  # Name of the passenger
    passenger_type = Column(String, nullable=False)  # "infant", "child", "kids", "adult", "senior"
    passenger_age = Column(Integer, nullable=False)  # Age in years (calculated from DOB)
    passenger_dob = Column(String, nullable=False)  # Date of birth in ISO format (YYYY-MM-DD)
    seat_required = Column(Integer, nullable=False, default=1)  # 1=Yes, 0=No (SQLite doesn't have boolean)
    
    # Fare breakdown fields
    base_fare = Column(Integer, nullable=False)  # Original fare before discount
    discount_percentage = Column(Integer, nullable=False, default=0)  # Discount percentage applied
    discount_amount = Column(Integer, nullable=False, default=0)  # Discount amount in currency
    final_fare = Column(Integer, nullable=False)  # Final fare after discount

# Made with Bob