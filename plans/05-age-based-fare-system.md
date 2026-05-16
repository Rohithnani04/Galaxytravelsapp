# Age-Based Fare System - Product Plan

**Date:** 2026-05-16  
**Feature:** Comprehensive age-based fare booking with 5 passenger categories

---

## Summary
Expand the current infant booking feature into a comprehensive age-based fare system supporting 5 passenger categories (Infant, Child, Kids, Adult, Senior Citizen) with automatic fare calculation, seat allocation rules, and validation.

**Target User:** Flight booking customers of all ages  
**Problem:** Current system only supports basic infant booking; lacks age-based pricing and seat allocation rules  
**Desired Outcome:** Automated fare calculation based on passenger age with clear UI indicators and business rule enforcement  
**Constraints:** Must maintain backward compatibility with existing bookings; database migration required

---

## MVP Card

**Goal:** Enable age-based fare booking with automatic discount calculation and seat allocation rules

**User:** Travelers booking flights for families with infants, children, and senior citizens

**Pain Point:** 
- Manual fare calculation is error-prone
- No clear indication of seat requirements
- Missing age-based discounts
- Confusing booking flow for families

**In Scope:**
- 5 passenger categories with age ranges (0-3, 4-8, 8-12, 12-60, 60+)
- Automatic fare calculation with category-specific discounts
- Seat allocation rules (infants no seat, others require seat)
- Age validation from date of birth
- Infant-adult dependency validation
- Fare breakdown display with discount labels
- Database schema updates for passenger metadata

**Out of Scope:**
- Group booking discounts
- Loyalty program integration
- Dynamic pricing based on demand
- Multi-currency support
- Refund policy variations by age

---

## Now / Next / Later Roadmap

**Now (MVP - Current Sprint):**
- Database schema migration for passenger metadata
- Backend fare calculation engine
- Age category classification logic
- Frontend passenger type selector
- Fare breakdown UI component
- Validation rules implementation

**Next (Post-MVP):**
- Configurable discount percentages per airline
- Bulk passenger entry for families
- Age verification document upload
- Seat preference selection by category
- Email notifications with fare breakdown

**Later (Future Enhancements):**
- Special assistance requests for seniors
- Unaccompanied minor booking flow
- Family seating optimization
- Age-based meal preferences
- Travel insurance recommendations by age

---

## Top 5 User Stories

**1. As a parent, I want to book an infant ticket without seat allocation so I can travel with my baby on my lap**
- Done when: Infant (0-3) can be added with "No Seat Required" label
- Done when: Infant fare is free or minimal (configurable)
- Done when: System prevents infant booking without adult

**2. As a family traveler, I want automatic child discounts so I don't have to calculate fares manually**
- Done when: Child (4-8) gets 30% discount automatically
- Done when: Fare breakdown shows original and discounted price
- Done when: "Child Fare Applied" badge displays clearly

**3. As a booking agent, I want age validation from DOB so incorrect passenger types are prevented**
- Done when: System calculates age from date of birth
- Done when: Passenger type auto-assigns based on calculated age
- Done when: Manual age entry is validated against DOB

**4. As a senior citizen, I want to see my discount applied automatically so I know I'm getting the best price**
- Done when: Senior (60+) discount applies automatically
- Done when: Discount percentage is configurable (default 20%)
- Done when: "Senior Citizen Discount" label shows in UI

**5. As a system admin, I want clear fare calculation logic so I can troubleshoot pricing issues**
- Done when: Fare calculation function has detailed comments
- Done when: Each discount rule is documented
- Done when: Test cases cover all age categories

---

## Success Metrics

**Primary:** 
- 80% of family bookings use age-based fare system within 2 weeks

**Secondary:**
- Average booking time reduces by 30 seconds
- Fare calculation errors drop to <1%

**Guardrail:**
- No increase in booking abandonment rate
- Zero revenue loss from incorrect discounts

---

## Business Rules

### Age Categories & Fare Rules

| Category | Age Range | Seat Required | Discount | Label |
|----------|-----------|---------------|----------|-------|
| Infant | 0-3 years | No | Free/Minimal | "Infant - No Seat Required" |
| Child | 4-8 years | Yes | 30% off | "Child Fare Applied (30% Discount)" |
| Kids | 8-12 years | Yes | None | "Kids Fare" |
| Adult | 12-60 years | Yes | None | Standard |
| Senior | 60+ years | Yes | 20% off | "Senior Citizen Discount Applied" |

### Validation Rules

1. **Infant Dependency:** At least one adult (12-60) must exist if infant is added
2. **Age Validation:** Age calculated from DOB must match entered age (±1 year tolerance)
3. **Seat Allocation:** Only infants can have `seatRequired: false`
4. **Fare Calculation:** Discounts apply to base fare only, not taxes/fees

### Fare Calculation Formula

```
baseFare = flight.fare_per_seat
discountPercentage = getDiscountByCategory(passengerType)
discountAmount = baseFare * (discountPercentage / 100)
finalFare = baseFare - discountAmount
```

**Example:**
- Adult Fare: ₹5000 (0% discount) = ₹5000
- Child Fare: ₹5000 (30% discount) = ₹3500
- Senior Fare: ₹5000 (20% discount) = ₹4000
- Infant Fare: ₹5000 (100% discount) = ₹0

---

## Database Schema Changes

### Booking Model Updates

```python
# New fields to add
passenger_type: str  # "infant", "child", "kids", "adult", "senior"
passenger_age: int
passenger_dob: str  # ISO date format
seat_required: bool
discount_percentage: float
base_fare: float
final_fare: float
```

### Migration Strategy

1. Add new fields with nullable=True
2. Backfill existing bookings with default values (adult, age=30, seat_required=True)
3. Update application logic to use new fields
4. Make fields required in future schema version

---

## Implementation Checklist

**Backend:**
- [ ] Update Booking model with passenger metadata fields
- [ ] Create fare calculation utility function
- [ ] Add age category classification logic
- [ ] Update booking service validation
- [ ] Modify REST API endpoints
- [ ] Add comprehensive test cases

**Frontend:**
- [ ] Create passenger type selector component
- [ ] Add date of birth picker
- [ ] Build fare breakdown display
- [ ] Implement age validation logic
- [ ] Update booking modal UI
- [ ] Add discount badges/labels
- [ ] Update booking card display

**Testing:**
- [ ] Unit tests for fare calculation
- [ ] Integration tests for booking flow
- [ ] Edge case testing (boundary ages)
- [ ] Validation rule testing
- [ ] UI/UX testing with real users

---

## Risks & Open Questions

**Risks:**
1. **Database Migration:** Existing bookings lack passenger metadata - need migration strategy
2. **Fare Conflicts:** Multiple discounts (age + promo) may conflict - need precedence rules
3. **Performance:** Fare calculation on every booking may slow down system

**Open Questions:**
1. Should infant age range be 0-2 or 0-3? (User specified 0-3, conflicts with existing 0-2)
2. What happens if DOB is not provided? Fallback to manual age entry?
3. Should we allow multiple infants per adult or enforce 1:1 ratio?
4. How to handle international age rules (vary by country)?
5. Should discount percentages be configurable per flight/airline?

---

## Recommended Next Decision

**Approve the age range change from 0-2 to 0-3 for infants** to align with user requirements, then proceed with database schema design for the 5-category system.

// Made with Bob