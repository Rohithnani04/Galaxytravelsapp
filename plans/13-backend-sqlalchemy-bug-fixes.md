# Backend SQLAlchemy Bug Fixes

**Date:** 2026-05-18  
**Status:** In Progress  
**Priority:** Critical

## Problem Summary

The backend has SQLAlchemy/database errors preventing proper operation. The seed script is missing required fields that were added in recent feature implementations.

## Identified Bugs

### 1. Missing Required Fields in seed.py (CRITICAL)

**Location:** [`booking_system_backend/seed.py`](../booking_system_backend/seed.py:129-145)

**Issue:** The `Booking` model has three required fields that are not being set in the seed script:
- `total_passengers` (line 45 in models.py) - defaults to 1
- `total_fare` (line 46 in models.py) - defaults to 0  
- `seats_consumed` (line 47 in models.py) - defaults to 1

**Impact:** Database seeding fails or creates invalid booking records.

**Root Cause:** These fields were added for the multi-passenger booking feature but the seed script wasn't updated.

**Fix Required:**
```python
# In seed.py, line 129-145, add these fields:
bookings.append(Booking(
    user_id=user.user_id,
    flight_id=seat_class.flight_id,
    seat_class_id=seat_class.seat_class_id,
    status=status,
    booking_time=booking_time,
    cancellation_time=None,
    total_passengers=1,  # ADD THIS
    total_fare=final_fare,  # ADD THIS
    seats_consumed=seat_required,  # ADD THIS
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
```

### 2. Relationship Definition Verification

**Location:** [`booking_system_backend/models.py`](../booking_system_backend/models.py:48)

**Current State:** 
```python
passengers = relationship("BookingPassenger", back_populates="booking", cascade="all, delete-orphan")
```

**Status:** This appears correct, but needs verification that:
- The `BookingPassenger` model has matching `back_populates="booking"`
- The cascade behavior is appropriate for the use case
- No circular import issues exist

**Verification:** Line 77 in models.py shows `booking = relationship("Booking", back_populates="passengers")` - this is correct.

### 3. Database Initialization Order

**Location:** [`booking_system_backend/db.py`](../booking_system_backend/db.py:1-22)

**Current State:** Imports models at top level, which is standard but could cause issues.

**Status:** Appears correct - this is the standard SQLAlchemy pattern.

## Fix Implementation Plan

### Step 1: Update seed.py
- Add `total_passengers=1` to all booking creations
- Add `total_fare=final_fare` to all booking creations  
- Add `seats_consumed=seat_required` to all booking creations

### Step 2: Verify Model Relationships
- Confirm `BookingPassenger.booking` relationship is correct
- Ensure no circular import issues
- Check cascade behavior is appropriate

### Step 3: Test Database Operations
- Delete existing `booking.db` file
- Run `python seed.py` to test seeding
- Start server with `python server.py`
- Verify no SQLAlchemy errors in logs

### Step 4: Validate API Endpoints
- Test `/flights` endpoint
- Test `/book` endpoint with single passenger
- Test `/bookings/multi-passenger` endpoint
- Test `/bookings/{user_id}` endpoint

## Expected Outcomes

After fixes:
1. ✅ Database seeds successfully without errors
2. ✅ All booking records have required fields populated
3. ✅ Server starts without SQLAlchemy warnings
4. ✅ All API endpoints function correctly
5. ✅ Multi-passenger bookings work as expected

## Testing Checklist

- [ ] Delete `booking.db`
- [ ] Run `python seed.py` - should complete without errors
- [ ] Check seed output shows "Database seeded with age-based fare system demo data!"
- [ ] Run `python server.py` - should start on port 8080
- [ ] Test GET `/flights` - should return flight list
- [ ] Test POST `/book` - should create single passenger booking
- [ ] Test POST `/bookings/multi-passenger` - should create multi-passenger booking
- [ ] Test GET `/bookings/{user_id}` - should return user's bookings
- [ ] Run `pytest` - all tests should pass

## Related Files

- [`booking_system_backend/models.py`](../booking_system_backend/models.py) - Database models
- [`booking_system_backend/seed.py`](../booking_system_backend/seed.py) - Seed script (needs fix)
- [`booking_system_backend/db.py`](../booking_system_backend/db.py) - Database configuration
- [`booking_system_backend/services/booking.py`](../booking_system_backend/services/booking.py) - Booking service logic
- [`booking_system_backend/server.py`](../booking_system_backend/server.py) - FastAPI server

## Notes

- The bug was introduced when multi-passenger booking feature was added
- The `Booking` model was extended with new fields but seed script wasn't updated
- This is a common issue when adding required fields to existing models
- Future prevention: Always update seed scripts when adding required model fields

# Made with Bob