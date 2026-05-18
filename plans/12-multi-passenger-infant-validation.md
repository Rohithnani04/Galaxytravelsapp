# Multi-Passenger Booking with Infant-Adult Validation

**Created:** 2026-05-18  
**Status:** Planning  
**Priority:** High  
**Made with Bob**

## Problem Statement

Current system books **one passenger at a time**. Infants (0-3 years) require adult supervision but the system has no way to enforce this within a single booking transaction. The validation at line 124-136 in [`booking.py`](../booking_system_backend/services/booking.py:124) assumes the user making the booking is an adult, which is incorrect.

**Current Issue:**
```python
# Line 128 in booking.py - INCORRECT ASSUMPTION
has_adult = True  # Assume user making booking is adult for now
```

## Solution Overview

Implement **multi-passenger booking** where users can add multiple passengers (adults, children, infants) in a single transaction, with proper infant-adult validation.

## Architecture Changes

### 1. Database Schema

**Option A: Single Booking with Multiple Passengers (Recommended)**
```python
# New table: booking_passengers
class BookingPassenger(Base):
    __tablename__ = 'booking_passengers'
    passenger_id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer, ForeignKey('bookings.booking_id'), nullable=False)
    passenger_name = Column(String, nullable=False)
    passenger_type = Column(String, nullable=False)
    passenger_age = Column(Integer, nullable=False)
    passenger_dob = Column(String, nullable=False)
    seat_required = Column(Integer, nullable=False, default=1)
    base_fare = Column(Integer, nullable=False)
    discount_percentage = Column(Integer, nullable=False, default=0)
    discount_amount = Column(Integer, nullable=False, default=0)
    final_fare = Column(Integer, nullable=False)

# Update Booking model
class Booking(Base):
    __tablename__ = 'bookings'
    booking_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    flight_id = Column(Integer, ForeignKey('flights.flight_id'), nullable=False)
    seat_class_id = Column(Integer, ForeignKey('seat_classes.seat_class_id'), nullable=False)
    status = Column(String, nullable=False)
    booking_time = Column(String, nullable=False)
    cancellation_time = Column(String, nullable=True)
    total_passengers = Column(Integer, nullable=False)
    total_fare = Column(Integer, nullable=False)
    seats_consumed = Column(Integer, nullable=False)  # Excludes infants
```

**Option B: Keep Current Schema (Simpler Migration)**
- Keep one booking per passenger
- Add `booking_group_id` to link related bookings
- Validate infant-adult ratio within the group

### 2. API Schema Changes

```python
# New request schema
class PassengerData(BaseModel):
    passenger_name: str
    passenger_dob: str  # ISO format YYYY-MM-DD

class MultiPassengerBookingRequest(BaseModel):
    user_id: int
    name: str
    flight_id: int
    seat_class_id: int
    passengers: List[PassengerData]  # 1-10 passengers

# Response includes all passengers
class MultiPassengerBookingOut(BaseModel):
    booking_id: int
    user_id: int
    flight_id: int
    seat_class_id: int
    status: str
    booking_time: str
    passengers: List[PassengerOut]
    total_fare: int
    seats_consumed: int
```

### 3. Validation Logic

```python
def validate_multi_passenger_booking(passengers: List[PassengerData]) -> tuple[bool, str | None]:
    """
    Validate multi-passenger booking rules:
    1. At least 1 passenger required
    2. Maximum 10 passengers per booking
    3. Each infant must have at least 1 adult
    4. Infant-to-adult ratio: 1:1 maximum
    """
    if len(passengers) < 1:
        return False, "At least one passenger is required"
    
    if len(passengers) > 10:
        return False, "Maximum 10 passengers allowed per booking"
    
    # Count passenger types
    infant_count = 0
    adult_count = 0
    
    for passenger in passengers:
        age = calculate_age_from_dob(passenger.passenger_dob)
        ptype = classify_passenger_type(age)
        
        if ptype == "infant":
            infant_count += 1
        elif ptype == "adult":
            adult_count += 1
    
    # Validate infant-adult ratio
    if infant_count > 0 and adult_count == 0:
        return False, "Infant passengers require at least one adult (12-59 years) in the booking"
    
    if infant_count > adult_count:
        return False, f"Cannot book {infant_count} infants with only {adult_count} adult(s). Maximum 1 infant per adult."
    
    return True, None
```

## Implementation Plan

### Phase 1: Backend Changes (Recommended Approach: Option A)

1. **Create migration script** for new `booking_passengers` table
2. **Update models.py** with new schema
3. **Update schemas.py** with multi-passenger request/response
4. **Create new service function** `book_flight_multi_passenger()`
5. **Add validation** for infant-adult ratio
6. **Update seat inventory logic** to handle multiple passengers
7. **Keep backward compatibility** with single-passenger endpoint

### Phase 2: Frontend Changes

1. **Update BookingModal** to support multiple passengers
2. **Add passenger list UI** with add/remove functionality
3. **Show real-time validation** for infant-adult ratio
4. **Display fare breakdown** per passenger and total
5. **Update booking confirmation** to show all passengers
6. **Update MyBookings** to display multi-passenger bookings

### Phase 3: Testing

1. **Unit tests** for validation logic
2. **Integration tests** for multi-passenger booking flow
3. **Edge cases:**
   - 1 adult + 1 infant (valid)
   - 2 adults + 2 infants (valid)
   - 1 adult + 2 infants (invalid)
   - 0 adults + 1 infant (invalid)
   - 10 passengers mixed types (valid)
   - 11 passengers (invalid)

## User Experience Flow

### Booking Flow
1. User selects flight and seat class
2. Modal opens with "Add Passenger" button
3. User adds first passenger (adult)
4. User clicks "Add Another Passenger"
5. User adds infant passenger
6. System validates infant-adult ratio in real-time
7. Shows fare breakdown for all passengers
8. User confirms booking
9. All passengers booked in single transaction

### Validation Messages
- ✅ "1 adult, 1 infant - Valid booking"
- ❌ "Infants require at least one adult passenger"
- ❌ "Cannot book 2 infants with only 1 adult"
- ✅ "2 adults, 2 infants - Valid booking"

## Migration Strategy

### For Existing Bookings
```sql
-- Migrate existing bookings to new schema
INSERT INTO booking_passengers (
    booking_id, passenger_name, passenger_type, passenger_age,
    passenger_dob, seat_required, base_fare, discount_percentage,
    discount_amount, final_fare
)
SELECT 
    booking_id, passenger_name, passenger_type, passenger_age,
    passenger_dob, seat_required, base_fare, discount_percentage,
    discount_amount, final_fare
FROM bookings;

-- Update bookings table with aggregated data
UPDATE bookings SET
    total_passengers = 1,
    total_fare = final_fare,
    seats_consumed = seat_required;
```

## API Endpoints

### New Endpoint
```
POST /bookings/multi-passenger
Request: MultiPassengerBookingRequest
Response: MultiPassengerBookingOut | ErrorResponse
```

### Keep Existing (Backward Compatible)
```
POST /bookings
Request: BookingRequest (single passenger)
Response: BookingOut | ErrorResponse
```

## Success Metrics

1. **Infant Booking Compliance:** 100% of infant bookings have adult companion
2. **Multi-Passenger Adoption:** % of bookings with >1 passenger
3. **Booking Completion Rate:** Should remain >85%
4. **Error Rate:** <2% for multi-passenger bookings

## Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Database migration complexity | High | Thorough testing, rollback plan |
| Breaking existing API clients | High | Keep backward compatibility |
| UI complexity for multiple passengers | Medium | Progressive disclosure, clear validation |
| Performance with 10 passengers | Low | Batch operations, optimize queries |

## Open Questions

1. **Should we allow editing passengers after booking?**
   - Recommendation: No for MVP, add in Phase 2

2. **Can users book multiple infants with multiple adults?**
   - Recommendation: Yes, enforce 1:1 ratio (2 adults = max 2 infants)

3. **Should infant age be validated at check-in time?**
   - Recommendation: Yes, but out of scope for this feature

4. **Maximum passengers per booking?**
   - Recommendation: 10 passengers (industry standard for group bookings)

## Recommended Decision

**Approve Option A (New booking_passengers table)** for implementation because:
- Clean separation of concerns
- Easier to query and display multi-passenger bookings
- Better data integrity
- Scalable for future features (seat selection, meal preferences per passenger)

Once approved, proceed with Phase 1 backend implementation.

---
*Made with Bob*