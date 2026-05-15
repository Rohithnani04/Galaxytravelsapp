# Seat Classes Implementation Plan

## Overview
Implement three seat classes (Economy, Business, Galaxium) for Galaxium Travels booking system with differentiated pricing and seat allocation per flight.

## Business Requirements

### Seat Classes
- **Economy**: Base class, standard pricing
- **Business**: Premium class, 1.5x Economy price
- **Galaxium**: Luxury class, 3x Economy price

### Seat Distribution
- Economy: 50% of total seats
- Business: 35% of total seats
- Galaxium: 15% of total seats

### Pricing Strategy
- Existing flight prices become Economy baseline
- Business = Economy × 1.5
- Galaxium = Economy × 3

## Architecture Changes

### Database Schema Changes

#### Current Flight Model
```python
class Flight(Base):
    flight_id: int (PK)
    origin: str
    destination: str
    departure_time: str
    arrival_time: str
    price: int                    # Single price
    seats_available: int          # Total seats
```

#### New Approach: Seat Class Table
Create new `SeatClass` table to track availability per class:

```python
class SeatClass(Base):
    seat_class_id: int (PK)
    flight_id: int (FK -> flights.flight_id)
    class_type: str              # 'economy', 'business', 'galaxium'
    price: int                   # Class-specific price
    seats_available: int         # Class-specific availability
    total_seats: int             # Class capacity
```

#### Updated Booking Model
```python
class Booking(Base):
    booking_id: int (PK)
    user_id: int (FK)
    flight_id: int (FK)
    seat_class_id: int (FK -> seat_classes.seat_class_id)  # NEW
    status: str
    booking_time: str
```

### Why This Approach?

**Advantages:**
- Maintains backward compatibility (Flight table structure mostly unchanged)
- Flexible: Easy to add/remove seat classes
- Scalable: Can have different class distributions per flight
- Clear separation: Flight defines route/schedule, SeatClass defines pricing/capacity

**Alternative Considered (Rejected):**
- Adding `economy_seats`, `business_seats`, `galaxium_seats` columns to Flight table
- Rejected because: Less flexible, harder to query, violates normalization

## Implementation Steps

### Phase 1: Backend Database & Models
1. Create [`SeatClass`](booking_system_backend/models.py) model in models.py
2. Update [`Booking`](booking_system_backend/models.py) model to include `seat_class_id`
3. Create database migration strategy (see separate document)
4. Update [`FlightOut`](booking_system_backend/schemas.py) schema to include seat classes
5. Create `SeatClassOut` schema

### Phase 2: Backend Services
1. Update [`list_flights()`](booking_system_backend/services/flight.py) to include seat class data
2. Update [`book_flight()`](booking_system_backend/services/booking.py) to:
   - Accept `seat_class_id` parameter
   - Validate seat availability for specific class
   - Decrement correct class seats
3. Update [`cancel_booking()`](booking_system_backend/services/booking.py) to restore correct class seats
4. Update [`get_bookings()`](booking_system_backend/services/booking.py) to include seat class info

### Phase 3: Backend API Endpoints
1. Update `/flights` GET endpoint response structure
2. Update `/book` POST endpoint to accept `seat_class_id`
3. Update `/bookings/{user_id}` GET endpoint response
4. Add `/flights/{flight_id}/seat-classes` GET endpoint (optional, for detailed view)

### Phase 4: Backend Seed Data
1. Update [`seed.py`](booking_system_backend/seed.py) to:
   - Calculate seat distribution (50/35/15%)
   - Create SeatClass entries for each flight
   - Use existing prices as Economy baseline
   - Generate Business (1.5x) and Galaxium (3x) prices

### Phase 5: Backend Tests
1. Update [`test_services.py`](booking_system_backend/tests/test_services.py):
   - Test seat class creation
   - Test booking with specific class
   - Test seat availability per class
   - Test cancellation restores correct class
2. Update [`test_rest.py`](booking_system_backend/tests/test_rest.py):
   - Test API endpoints with seat classes
   - Test booking request validation

### Phase 6: Frontend Types
1. Update [`Flight`](booking_system_frontend/src/types/index.ts) interface to include seat classes array
2. Create `SeatClass` interface
3. Update [`BookingRequest`](booking_system_frontend/src/types/index.ts) to include `seat_class_id`
4. Update [`Booking`](booking_system_frontend/src/types/index.ts) interface

### Phase 7: Frontend Components
1. Update [`FlightCard`](booking_system_frontend/src/components/flights/FlightCard.tsx):
   - Display all three seat classes
   - Show price and availability per class
   - Add class selector UI
2. Update [`BookingModal`](booking_system_frontend/src/components/bookings/BookingModal.tsx):
   - Show selected seat class
   - Display class-specific price
   - Pass `seat_class_id` to booking API
3. Update [`BookingCard`](booking_system_frontend/src/components/bookings/BookingCard.tsx):
   - Display booked seat class
   - Show class-specific details

### Phase 8: Frontend Services
1. Update [`api.ts`](booking_system_frontend/src/services/api.ts):
   - Update `bookFlight()` to include `seat_class_id`
   - Handle new response structures

## Data Migration Strategy

### Existing Data Handling
1. **Flights**: Keep existing records, treat current `price` as Economy price
2. **Bookings**: Assign all existing bookings to Economy class by default
3. **Seat Classes**: Generate for all existing flights based on current `seats_available`

### Migration Steps (Detailed in separate document)
1. Create `seat_classes` table
2. Populate with data from existing flights
3. Add `seat_class_id` column to bookings (nullable initially)
4. Update existing bookings to reference Economy class
5. Make `seat_class_id` non-nullable

## UI/UX Considerations

### Flight Card Design
```
┌─────────────────────────────────────┐
│ Earth → Mars                        │
│ Flight #1                           │
├─────────────────────────────────────┤
│ Departure: Jan 1, 2099 09:00       │
│ Arrival: Jan 1, 2099 17:00         │
│ Duration: 8h 0m                     │
├─────────────────────────────────────┤
│ ┌─ Economy ────────────────────┐   │
│ │ $1,000,000  •  3 seats left  │   │
│ └──────────────────────────────┘   │
│ ┌─ Business ───────────────────┐   │
│ │ $1,500,000  •  2 seats left  │   │
│ └──────────────────────────────┘   │
│ ┌─ Galaxium ───────────────────┐   │
│ │ $3,000,000  •  1 seat left   │   │
│ └──────────────────────────────┘   │
└─────────────────────────────────────┘
```

### Booking Flow
1. User clicks on seat class in FlightCard
2. BookingModal opens with selected class pre-filled
3. Modal shows class-specific price and benefits
4. User confirms booking for selected class

## Testing Strategy

### Unit Tests
- Service layer functions with seat classes
- Seat availability validation per class
- Price calculation per class

### Integration Tests
- End-to-end booking flow with different classes
- Cancellation and seat restoration
- Concurrent bookings for same class

### Manual Testing
- UI displays all classes correctly
- Booking flow works for each class
- Seat counts update properly
- Edge cases (last seat, sold out class)

## Rollout Plan

### Development
1. Implement backend changes (Phases 1-5)
2. Run all tests, ensure backward compatibility
3. Implement frontend changes (Phases 6-8)
4. Test integration

### Deployment
1. Deploy backend with migration scripts
2. Verify data migration successful
3. Deploy frontend
4. Monitor for issues

## Risk Mitigation

### Potential Issues
1. **Data migration fails**: Have rollback scripts ready
2. **Seat count mismatches**: Add validation checks in services
3. **Race conditions**: Use database transactions for booking
4. **Frontend breaking changes**: Version API if needed

### Backward Compatibility
- Keep Flight.price and Flight.seats_available for legacy support
- Deprecate gradually if needed
- Ensure old bookings still display correctly

## Success Metrics
- All existing bookings preserved and accessible
- Users can book any of the three classes
- Seat availability accurate per class
- No data loss during migration
- UI clearly shows class options and pricing

## Timeline Estimate
- Backend implementation: 2-3 days
- Frontend implementation: 2-3 days
- Testing and refinement: 1-2 days
- **Total: 5-8 days**

---
*Made with Bob*