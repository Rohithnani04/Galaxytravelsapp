# Multi-Passenger Infant Validation Planning

**Date:** 2026-05-18  
**Task:** Change infant booking validation to require adult in same transaction

## Problem Identified

Current system books one passenger at a time. Line 128 in [`booking.py`](../booking_system_backend/services/booking.py:128) has incorrect assumption:
```python
has_adult = True  # Assume user making booking is adult for now
```

This means infants can be booked alone, violating airline safety rules.

## Solution Designed

Implement multi-passenger booking system where:
- Users add multiple passengers in single transaction
- System validates infant-adult ratio (1:1 max)
- Infants cannot be booked without adult companion

## Key Design Decisions

1. **Database Schema:** New `booking_passengers` table (Option A)
   - Cleaner separation
   - Better scalability
   - Easier queries

2. **API Design:** New multi-passenger endpoint + keep backward compatibility
   - `/bookings/multi-passenger` (new)
   - `/bookings` (existing, single passenger)

3. **Validation Rules:**
   - 1-10 passengers per booking
   - Infant count ≤ adult count
   - Real-time validation in UI

4. **Migration Strategy:** Migrate existing single-passenger bookings to new schema

## Implementation Phases

1. Backend: Database + API + validation
2. Frontend: Multi-passenger UI + real-time validation
3. Testing: Unit + integration + edge cases

## Plan Document Created

Comprehensive plan in [`plans/12-multi-passenger-infant-validation.md`](../plans/12-multi-passenger-infant-validation.md:1) with:
- Architecture changes
- API schemas
- Validation logic
- Migration strategy
- User experience flow
- Success metrics
- Risk mitigation

## Next Steps

Awaiting user approval to proceed with implementation in Code mode.

---
*Made with Bob*