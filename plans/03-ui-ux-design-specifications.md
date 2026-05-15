# UI/UX Design Specifications for Seat Classes

## Overview
This document defines the user interface and user experience design for the three-tier seat class system (Economy, Business, Galaxium) in the Galaxium Travels booking system.

## Design Principles

### Visual Hierarchy
- **Economy**: Standard styling, accessible baseline
- **Business**: Enhanced styling, premium feel
- **Galaxium**: Luxury styling, exclusive appearance

### Color Scheme (Cosmic Theme)
```css
/* Existing theme colors */
--cosmic-purple: #8B5CF6
--alien-green: #10B981
--solar-orange: #F59E0B
--star-white: #F9FAFB

/* New seat class colors */
--economy-blue: #3B82F6      /* Trustworthy, standard */
--business-gold: #F59E0B      /* Premium, valuable */
--galaxium-purple: #A855F7    /* Luxury, exclusive */
```

### Typography
- Class names: Bold, uppercase for emphasis
- Prices: Large, prominent display
- Availability: Clear, color-coded urgency

## Component Designs

### 1. FlightCard Component

#### Current Design Issues
- Single price display
- Single seat availability counter
- No class differentiation

#### New Design Structure

```
┌─────────────────────────────────────────────────────┐
│ 🚀 Earth → Mars                        Flight #1    │
├─────────────────────────────────────────────────────┤
│ 📅 Departure: Jan 1, 2099 • 09:00 AM              │
│ 📅 Arrival: Jan 1, 2099 • 05:00 PM                │
│ ⏱️  Duration: 8h 0m                                 │
├─────────────────────────────────────────────────────┤
│                                                     │
│ ┌─ ECONOMY ─────────────────────────────────────┐ │
│ │ 💺 $1,000,000                                  │ │
│ │ ✓ 3 seats available                            │ │
│ │                              [Book Economy] ─→ │ │
│ └───────────────────────────────────────────────┘ │
│                                                     │
│ ┌─ BUSINESS ────────────────────────────────────┐ │
│ │ 💼 $1,500,000                                  │ │
│ │ ✓ 2 seats available                            │ │
│ │ • Priority boarding • Extra legroom            │ │
│ │                             [Book Business] ─→ │ │
│ └───────────────────────────────────────────────┘ │
│                                                     │
│ ┌─ GALAXIUM ────────────────────────────────────┐ │
│ │ ⭐ $3,000,000                                  │ │
│ │ ✓ 1 seat available                             │ │
│ │ • VIP lounge • Luxury suite • Gourmet meals    │ │
│ │                            [Book Galaxium] ─→  │ │
│ └───────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

#### Implementation Details

**File**: [`booking_system_frontend/src/components/flights/FlightCard.tsx`](booking_system_frontend/src/components/flights/FlightCard.tsx)

```tsx
interface SeatClassCardProps {
  seatClass: SeatClass;
  onBook: () => void;
}

const SeatClassCard = ({ seatClass, onBook }: SeatClassCardProps) => {
  const isSoldOut = seatClass.seats_available === 0;
  const isLowSeats = seatClass.seats_available <= 2;
  
  // Class-specific styling
  const classStyles = {
    economy: {
      border: 'border-economy-blue',
      bg: 'bg-economy-blue/10',
      icon: '💺',
      benefits: []
    },
    business: {
      border: 'border-business-gold',
      bg: 'bg-business-gold/10',
      icon: '💼',
      benefits: ['Priority boarding', 'Extra legroom', 'Premium meals']
    },
    galaxium: {
      border: 'border-galaxium-purple',
      bg: 'bg-galaxium-purple/10',
      icon: '⭐',
      benefits: ['VIP lounge access', 'Luxury suite', 'Gourmet meals', 'Personal concierge']
    }
  };
  
  const style = classStyles[seatClass.class_type];
  
  return (
    <div className={`border-2 ${style.border} ${style.bg} rounded-lg p-4`}>
      {/* Class header */}
      <div className="flex items-center justify-between mb-3">
        <h4 className="text-lg font-bold uppercase tracking-wide">
          {style.icon} {seatClass.class_type}
        </h4>
        <span className="text-2xl font-bold">
          {formatCurrency(seatClass.price)}
        </span>
      </div>
      
      {/* Availability */}
      <div className={`text-sm mb-3 ${isLowSeats ? 'text-solar-orange' : 'text-star-white/70'}`}>
        {isSoldOut ? '❌ Sold Out' : `✓ ${seatClass.seats_available} seats available`}
      </div>
      
      {/* Benefits (Business & Galaxium only) */}
      {style.benefits.length > 0 && (
        <ul className="text-xs text-star-white/60 mb-3 space-y-1">
          {style.benefits.map((benefit, i) => (
            <li key={i}>• {benefit}</li>
          ))}
        </ul>
      )}
      
      {/* Book button */}
      <Button
        onClick={onBook}
        disabled={isSoldOut}
        variant={seatClass.class_type === 'galaxium' ? 'primary' : 'secondary'}
        className="w-full"
      >
        {isSoldOut ? 'Sold Out' : `Book ${seatClass.class_type}`}
      </Button>
    </div>
  );
};
```

### 2. BookingModal Component

#### Current Design Issues
- Shows single price
- No class information
- Generic confirmation

#### New Design Structure

```
┌─────────────────────────────────────────────────────┐
│              Confirm Your Booking                   │
│                                         [X] Close   │
├─────────────────────────────────────────────────────┤
│                                                     │
│ ┌─ Flight Details ────────────────────────────────┐│
│ │ 🚀 Earth → Mars                    Flight #1    ││
│ │                                                  ││
│ │ 📅 Departure: Jan 1, 2099 • 09:00 AM           ││
│ │ 📅 Arrival: Jan 1, 2099 • 05:00 PM             ││
│ │ ⏱️  Duration: 8h 0m                              ││
│ └──────────────────────────────────────────────────┘│
│                                                     │
│ ┌─ Selected Class ─────────────────────────────────┐│
│ │ ⭐ GALAXIUM CLASS                                ││
│ │                                                  ││
│ │ Your premium experience includes:               ││
│ │ ✓ VIP lounge access                             ││
│ │ ✓ Luxury suite with panoramic views             ││
│ │ ✓ Gourmet meals by celebrity chefs              ││
│ │ ✓ Personal concierge service                    ││
│ │ ✓ Priority boarding and disembarkation          ││
│ └──────────────────────────────────────────────────┘│
│                                                     │
│ ┌─ Passenger ──────────────────────────────────────┐│
│ │ Alice                                            ││
│ │ alice@example.com                                ││
│ └──────────────────────────────────────────────────┘│
│                                                     │
│ ┌─ Total Price ────────────────────────────────────┐│
│ │ 💰 $3,000,000                                    ││
│ └──────────────────────────────────────────────────┘│
│                                                     │
│  [Cancel]              [Confirm Booking] ─→        │
│                                                     │
│  By confirming, you agree to our terms             │
└─────────────────────────────────────────────────────┘
```

#### Implementation Details

**File**: [`booking_system_frontend/src/components/bookings/BookingModal.tsx`](booking_system_frontend/src/components/bookings/BookingModal.tsx)

```tsx
interface BookingModalProps {
  isOpen: boolean;
  onClose: () => void;
  flight: Flight | null;
  selectedClass: SeatClass | null;  // NEW
  onSuccess: () => void;
}

// Class benefits mapping
const CLASS_BENEFITS = {
  economy: [
    'Standard seating',
    'In-flight entertainment',
    'Complimentary snacks'
  ],
  business: [
    'Priority boarding',
    'Extra legroom seating',
    'Premium meal service',
    'Lounge access',
    'Priority baggage handling'
  ],
  galaxium: [
    'VIP lounge access',
    'Luxury suite with panoramic views',
    'Gourmet meals by celebrity chefs',
    'Personal concierge service',
    'Priority boarding and disembarkation',
    'Exclusive amenities kit'
  ]
};
```

### 3. BookingCard Component (My Bookings Page)

#### Current Design
- Shows flight details
- Shows booking status
- Cancel button

#### Enhanced Design

```
┌─────────────────────────────────────────────────────┐
│ Booking #12345                    ⭐ GALAXIUM       │
│ Status: Booked                                      │
├─────────────────────────────────────────────────────┤
│ 🚀 Earth → Mars                        Flight #1    │
│ 📅 Jan 1, 2099 • 09:00 AM → 05:00 PM              │
│ 💰 $3,000,000                                       │
│                                                     │
│ Booked on: Dec 15, 2098 • 10:30 AM                │
│                                                     │
│                              [Cancel Booking]      │
└─────────────────────────────────────────────────────┘
```

#### Implementation Details

**File**: [`booking_system_frontend/src/components/bookings/BookingCard.tsx`](booking_system_frontend/src/components/bookings/BookingCard.tsx)

```tsx
// Add class badge with appropriate styling
const ClassBadge = ({ classType }: { classType: string }) => {
  const badges = {
    economy: { icon: '💺', color: 'bg-economy-blue' },
    business: { icon: '💼', color: 'bg-business-gold' },
    galaxium: { icon: '⭐', color: 'bg-galaxium-purple' }
  };
  
  const badge = badges[classType];
  
  return (
    <span className={`${badge.color} px-3 py-1 rounded-full text-xs font-bold uppercase`}>
      {badge.icon} {classType}
    </span>
  );
};
```

## Responsive Design

### Mobile Layout (< 768px)

```
┌─────────────────────┐
│ Earth → Mars        │
│ Flight #1           │
├─────────────────────┤
│ Jan 1, 2099         │
│ 09:00 AM → 05:00 PM │
│ Duration: 8h 0m     │
├─────────────────────┤
│ 💺 ECONOMY          │
│ $1,000,000          │
│ 3 seats left        │
│ [Book] ─→           │
├─────────────────────┤
│ 💼 BUSINESS         │
│ $1,500,000          │
│ 2 seats left        │
│ • Priority boarding │
│ • Extra legroom     │
│ [Book] ─→           │
├─────────────────────┤
│ ⭐ GALAXIUM         │
│ $3,000,000          │
│ 1 seat left         │
│ • VIP lounge        │
│ • Luxury suite      │
│ [Book] ─→           │
└─────────────────────┘
```

### Tablet Layout (768px - 1024px)

```
┌───────────────────────────────────────┐
│ Earth → Mars              Flight #1   │
├───────────────────────────────────────┤
│ Jan 1, 2099 • 09:00 AM → 05:00 PM    │
│ Duration: 8h 0m                       │
├───────────────────────────────────────┤
│ ┌─ ECONOMY ──────┐ ┌─ BUSINESS ────┐ │
│ │ $1,000,000     │ │ $1,500,000    │ │
│ │ 3 seats        │ │ 2 seats       │ │
│ │ [Book] ─→      │ │ [Book] ─→     │ │
│ └────────────────┘ └───────────────┘ │
│ ┌─ GALAXIUM ─────────────────────────┐│
│ │ $3,000,000 • 1 seat • VIP lounge  ││
│ │                        [Book] ─→   ││
│ └────────────────────────────────────┘│
└───────────────────────────────────────┘
```

## Interactive States

### Hover States
- **Economy**: Subtle blue glow
- **Business**: Gold shimmer effect
- **Galaxium**: Purple gradient animation

### Loading States
- Skeleton loaders for seat class cards
- Disabled state with opacity reduction
- Loading spinner on book buttons

### Error States
- Red border for sold out classes
- Warning icon for low availability
- Error messages in toast notifications

## Accessibility

### ARIA Labels
```tsx
<button
  aria-label={`Book ${seatClass.class_type} class for ${flight.origin} to ${flight.destination}`}
  aria-disabled={isSoldOut}
>
  Book {seatClass.class_type}
</button>
```

### Keyboard Navigation
- Tab through seat class options
- Enter to select/book
- Escape to close modal
- Arrow keys for class selection

### Screen Reader Support
- Announce seat availability changes
- Describe class benefits
- Confirm booking details before submission

## Animation & Transitions

### Micro-interactions
```css
/* Seat class card hover */
.seat-class-card:hover {
  transform: translateY(-4px);
  transition: transform 0.3s ease;
}

/* Price pulse for low availability */
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.low-seats .price {
  animation: pulse 2s infinite;
}

/* Galaxium class shimmer */
@keyframes shimmer {
  0% { background-position: -1000px 0; }
  100% { background-position: 1000px 0; }
}

.galaxium-card {
  background: linear-gradient(
    90deg,
    transparent,
    rgba(168, 85, 247, 0.2),
    transparent
  );
  background-size: 1000px 100%;
  animation: shimmer 3s infinite;
}
```

### Page Transitions
- Fade in seat class cards sequentially
- Slide up animation for booking modal
- Success confetti animation on booking confirmation

## User Flow Diagrams

### Booking Flow with Seat Classes

```mermaid
graph TD
    A[View Flights Page] --> B[Browse Available Flights]
    B --> C[Select Flight Card]
    C --> D{Choose Seat Class}
    D -->|Economy| E[Click Book Economy]
    D -->|Business| F[Click Book Business]
    D -->|Galaxium| G[Click Book Galaxium]
    E --> H[Booking Modal Opens]
    F --> H
    G --> H
    H --> I[Review Flight Details]
    I --> J[Review Selected Class Benefits]
    J --> K[Review Total Price]
    K --> L{Confirm?}
    L -->|Yes| M[Submit Booking]
    L -->|No| N[Close Modal]
    M --> O{Success?}
    O -->|Yes| P[Show Success Toast]
    O -->|No| Q[Show Error Message]
    P --> R[Redirect to My Bookings]
    Q --> H
    N --> C
```

### Class Comparison Flow

```mermaid
graph LR
    A[User Views Flight] --> B[Sees 3 Class Options]
    B --> C[Compares Prices]
    B --> D[Compares Benefits]
    B --> E[Checks Availability]
    C --> F[Makes Decision]
    D --> F
    E --> F
    F --> G[Selects Class]
    G --> H[Proceeds to Book]
```

## Design Tokens

### Spacing
```css
--space-class-card: 1rem;
--space-class-gap: 0.75rem;
--space-benefit-item: 0.5rem;
```

### Border Radius
```css
--radius-class-card: 0.75rem;
--radius-class-badge: 9999px;
```

### Shadows
```css
--shadow-economy: 0 4px 6px rgba(59, 130, 246, 0.1);
--shadow-business: 0 4px 6px rgba(245, 158, 11, 0.2);
--shadow-galaxium: 0 8px 16px rgba(168, 85, 247, 0.3);
```

## Testing Checklist

### Visual Testing
- [ ] All three classes display correctly
- [ ] Colors match design system
- [ ] Icons render properly
- [ ] Responsive layouts work on all breakpoints
- [ ] Hover states function correctly

### Functional Testing
- [ ] Can book each class type
- [ ] Sold out classes are disabled
- [ ] Low availability warnings show
- [ ] Modal displays correct class info
- [ ] Price calculations are accurate

### Accessibility Testing
- [ ] Keyboard navigation works
- [ ] Screen reader announces correctly
- [ ] Color contrast meets WCAG AA
- [ ] Focus indicators visible
- [ ] Error messages are clear

## Implementation Priority

### Phase 1: Core Components
1. Update FlightCard with seat class cards
2. Update BookingModal with class selection
3. Update BookingCard with class badge

### Phase 2: Enhancements
1. Add hover animations
2. Implement responsive layouts
3. Add loading states

### Phase 3: Polish
1. Add micro-interactions
2. Implement accessibility features
3. Add success animations

## Success Metrics

### User Experience
- Users can easily distinguish between classes
- Booking flow is intuitive and clear
- Class benefits are immediately visible
- Price comparison is straightforward

### Technical
- Components render in < 100ms
- Animations run at 60fps
- Accessible to screen readers
- Works on all major browsers

---
*Made with Bob*