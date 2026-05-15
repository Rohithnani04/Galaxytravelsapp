from sqlalchemy.orm import Session
from models import Flight, SeatClass
from schemas import FlightOut, SeatClassOut


def list_flights(db: Session) -> list[FlightOut]:
    """List all available flights with seat class information."""
    flights = db.query(Flight).all()
    result = []
    
    for flight in flights:
        # Get seat classes for this flight
        seat_classes = db.query(SeatClass).filter(
            SeatClass.flight_id == flight.flight_id
        ).all()
        
        # Convert to FlightOut with seat classes
        flight_dict = {
            'flight_id': flight.flight_id,
            'origin': flight.origin,
            'destination': flight.destination,
            'departure_time': flight.departure_time,
            'arrival_time': flight.arrival_time,
            'price': flight.price,
            'seats_available': flight.seats_available,
            'seat_classes': [SeatClassOut.model_validate(sc) for sc in seat_classes]
        }
        result.append(FlightOut(**flight_dict))
    
    return result

# Made with Bob
