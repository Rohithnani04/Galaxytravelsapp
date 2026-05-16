# Infant Booking Feature - Product Plan

**Created:** 2026-05-16  
**Status:** Planning  
**Made with Bob**

## MVP Card

### Goal
Enable parents/guardians to book flights with infants following standard airline rules.

### User
Parents and guardians traveling with infants (children aged 0-2 years).

### Pain Point
Current system doesn't support infant bookings, forcing families to either:
- Skip booking infants entirely (compliance risk)
- Book infants as regular passengers (incorrect pricing/seat allocation)
- Contact support manually (poor user experience)

### In Scope (MVP)
- Add infant passenger type to booking flow
- Validate infant age (0-2 years) at booking time
- Apply 10% discount on adult fare for infants
- Enforce 1 infant per adult rule
- Track infant count without consuming seat inventory
- Display infant details in booking confirmation
- Show infant passengers in "My Bookings" view

### Out of Scope (MVP)
- Bassinet seat requests
- Special infant meal preferences
- Infant-specific travel documents/passport validation
- Lap infant vs. seat infant options
- Multi-infant bookings (>1 infant per adult)
- Infant baggage allowance tracking

## Roadmap: Now / Next / Later

### Now (MVP - Week 1-2)
- Database schema updates for infant passengers
- Backend API endpoints for infant booking validation
- Frontend UI for adding infant to booking
- Age validation and pricing calculation
- Basic infant display in bookings list

### Next (Post-MVP - Week 3-4)
- Infant travel document fields (passport number, nationality)
- Bassinet seat request option
- Enhanced infant details in booking confirmation email
- Admin dashboard to view infant statistics
- Infant baggage allowance tracking

### Later (Future Enhancements)
- Seat infant option (infant occupies own seat at child fare)
- Special meal requests for infants
- Multi-infant support (families with twins/multiple infants)
- Infant check-in reminders and requirements
- Integration with airline infant policies API

## User Stories

### Story 1: Book Flight with Infant
**As a** parent traveling with my infant  
**I want to** add my infant to my flight booking  
**So that** the airline knows my infant is traveling and I pay the correct fare

**Done when:**
- Booking form shows "Add Infant" option
- System validates infant age is 0-2 years
- Infant fare calculated as 10% of adult fare
- Booking confirmation shows both adult and infant details

### Story 2: Enforce One Infant Per Adult
**As a** booking system  
**I want to** prevent booking more than 1 infant per adult  
**So that** we comply with airline safety regulations

**Done when:**
- System blocks booking if infant count exceeds adult count
- Clear error message explains the 1:1 ratio requirement
- User can add multiple adults to book multiple infants

### Story 3: View Infant in My Bookings
**As a** user with infant bookings  
**I want to** see infant passenger details in my bookings list  
**So that** I can verify my infant is included in the reservation

**Done when:**
- Booking card displays infant name and age
- Infant fare shown separately from adult fare
- Total booking cost includes infant charges

### Story 4: Validate Infant Age
**As a** booking system  
**I want to** validate infant date of birth at booking time  
**So that** only eligible infants (0-2 years) are booked at infant fare

**Done when:**
- Date picker enforces valid date range (today minus 2 years to today)
- System calculates age from date of birth
- Error shown if infant is over 2 years old

### Story 5: Preserve Seat Inventory
**As a** flight inventory manager  
**I want to** ensure infant bookings don't consume seat inventory  
**So that** seat availability remains accurate for paying passengers

**Done when:**
- Infant booking doesn't decrement `seats_available`
- Only adult passenger count affects seat inventory
- System tracks infant count separately

## Success Metrics

### Primary Metric
**Infant Booking Adoption Rate:** % of bookings that include at least one infant
- **Target:** 8-12% of total bookings (industry average for family travel)
- **Measurement:** Track infant_count > 0 in bookings table

### Secondary Metrics
1. **Booking Completion Rate with Infants:** % of users who start infant booking and complete it
   - **Target:** >85% (should match or exceed standard booking completion)
   - **Measurement:** Compare infant booking starts vs. completions

2. **Average Revenue per Infant Booking:** Total revenue from bookings with infants / number of infant bookings
   - **Target:** Adult fare + 10% infant fare (validate pricing accuracy)
   - **Measurement:** Sum of booking amounts where infant_count > 0

### Guardrail Metric
**Infant Booking Error Rate:** % of infant bookings that fail validation or encounter errors
- **Target:** <2% (should be minimal with proper validation)
- **Measurement:** Track failed infant booking attempts vs. successful ones

## Technical Implementation Overview

### Database Changes
```python
# Add to Booking model
infant_count: int = 0
infant_name: str | None = None
infant_date_of_birth: str | None = None  # ISO format
infant_fare: float = 0.0
```

### API Changes
- Update `POST /bookings` to accept infant parameters
- Add validation for infant age and adult:infant ratio
- Modify pricing calculation to include infant fare
- Update booking response schema to include infant details

### Frontend Changes
- Add "Traveling with infant?" checkbox to booking modal
- Show infant details form when checkbox selected
- Display infant information in booking cards
- Update total price calculation to include infant fare

## Risks & Open Questions

### Risks
1. **Data Migration:** Existing bookings need default infant_count=0
2. **Pricing Complexity:** Need to handle edge cases (free flights, promotional fares)
3. **International Regulations:** Infant age limits vary by country (some use 0-23 months)

### Open Questions
1. Should we allow editing infant details after booking is confirmed?
2. How do we handle infant age validation at check-in (infant turns 2 before flight)?
3. Do we need to capture infant's full name or just first name?
4. Should infant bookings be cancellable separately from adult booking?

## Recommended Next Decision

**Approve MVP scope and proceed with database schema design.**

The MVP focuses on core infant booking functionality without overcomplicating the initial release. This allows us to:
- Deliver value quickly to families with infants
- Validate the feature with real users
- Gather feedback before building advanced features (bassinets, documents, etc.)

Once approved, the implementation can begin with database schema updates, followed by backend API changes, and finally frontend integration.

---
*Made with Bob*