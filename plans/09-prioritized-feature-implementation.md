# Prioritized Feature Implementation Plan

**Date:** 2026-05-16  
**Status:** Ready for Implementation  
**Priority:** HIGH - User-Requested Features

---

## Executive Summary

This document prioritizes and details implementation of user-requested features, organized by priority and complexity. The infant booking backend is already complete; this plan focuses on frontend integration and additional features.

---

## Feature Priority Matrix

### ✅ Already Implemented (Backend)
1. **Infant Booking System** - Complete backend with 5 passenger categories
   - Age 0-3: Infant (100% discount, no seat)
   - Age 4-8: Child (30% discount, seat required)
   - Age 8-12: Kid (20% discount, seat required)
   - Age 12-60: Adult (0% discount, seat required)
   - Age 60+: Senior (20% discount, seat required)

### 🔴 HIGH PRIORITY (Must Have - Week 1-2)
1. **Infant Booking Frontend** - Connect to existing backend
2. **Seat Selection UI** - Professional seat map
3. **Flight Filters** - Price, stops, time, airline
4. **Passenger Validation** - Name, email, phone, age
5. **IBM Carbon Design** - Enterprise UI transformation

### 🟡 MEDIUM PRIORITY (Should Have - Week 3-4)
6. **Modify Booking Feature** - Search by PNR, change details
7. **Payment Page** - UPI, cards, net banking
8. **Booking History Dashboard** - View, download, cancel
9. **E-ticket PDF Download** - Professional ticket with QR
10. **Fare Breakdown** - Detailed pricing display

### 🟢 LOW PRIORITY (Nice to Have - Week 5-6)
11. **Sorting Options** - Price, time, rating
12. **Baggage Selection** - 15kg, 25kg, 40kg
13. **Flight Status Tracker** - Real-time status
14. **Admin Panel** - Flight and booking management
15. **Dark Mode Toggle** - User preference

### 🚀 ADVANCED FEATURES (Resume-Level - Week 7-8)
16. **Real-Time Seat Availability** - Socket.io integration
17. **Multi-City Booking** - Complex itineraries
18. **AI Price Predictor** - ML-based fare prediction
19. **Smart Recommendations** - Nearby dates, better flights

---

## Detailed Implementation Plan

## WEEK 1: HIGH PRIORITY FEATURES (Part 1)

### Day 1-2: Infant Booking Frontend Integration (16 hours)

**Status:** Backend ✅ Complete | Frontend ❌ Pending

#### Step 1: Update TypeScript Types (2 hours)

**File:** `booking_system_frontend/src/types/passenger.ts`
```typescript
export type PassengerType = 'infant' | 'child' | 'kid' | 'adult' | 'senior';

export interface PassengerInfo {
  passenger_name: string;
  passenger_type: PassengerType;
  passenger_age: number;
  passenger_dob: string; // YYYY-MM-DD
  seat_required: boolean;
}

export interface FareBreakdown {
  base_fare: number;
  discount_percentage: number;
  discount_amount: number;
  final_fare: number;
}

export const PASSENGER_RULES = {
  infant: { 
    minAge: 0, 
    maxAge: 3, 
    discount: 100, 
    seatRequired: false,
    label: 'Infant (0-3 years)',
    requiresAdult: true
  },
  child: { 
    minAge: 4, 
    maxAge: 8, 
    discount: 30, 
    seatRequired: true,
    label: 'Child (4-8 years)',
    requiresAdult: false
  },
  kid: { 
    minAge: 9, 
    maxAge: 12, 
    discount: 20, 
    seatRequired: true,
    label: 'Kid (9-12 years)',
    requiresAdult: false
  },
  adult: { 
    minAge: 13, 
    maxAge: 60, 
    discount: 0, 
    seatRequired: true,
    label: 'Adult (13-60 years)',
    requiresAdult: false
  },
  senior: { 
    minAge: 61, 
    maxAge: 120, 
    discount: 20, 
    seatRequired: true,
    label: 'Senior (60+ years)',
    requiresAdult: false
  },
} as const;
```

#### Step 2: Create Date of Birth Picker Component (3 hours)

**File:** `booking_system_frontend/src/components/bookings/DateOfBirthPicker.tsx`
```typescript
import { useState } from 'react';
import DatePicker from 'react-datepicker';
import 'react-datepicker/dist/react-datepicker.css';
import { calculateAge, getPassengerType } from '../../services/validation';
import { PASSENGER_RULES } from '../../types/passenger';

interface DateOfBirthPickerProps {
  value: Date | null;
  onChange: (date: Date | null) => void;
  error?: string;
}

export function DateOfBirthPicker({ value, onChange, error }: DateOfBirthPickerProps) {
  const [age, setAge] = useState<number | null>(null);
  const [passengerType, setPassengerType] = useState<string>('');

  const handleDateChange = (date: Date | null) => {
    onChange(date);
    
    if (date) {
      const calculatedAge = calculateAge(date.toISOString().split('T')[0]);
      const type = getPassengerType(calculatedAge);
      setAge(calculatedAge);
      setPassengerType(PASSENGER_RULES[type].label);
    } else {
      setAge(null);
      setPassengerType('');
    }
  };

  return (
    <div className="space-y-2">
      <label className="block text-sm font-medium text-gray-300">
        Date of Birth *
      </label>
      <DatePicker
        selected={value}
        onChange={handleDateChange}
        dateFormat="dd/MM/yyyy"
        maxDate={new Date()}
        minDate={new Date('1900-01-01')}
        showYearDropdown
        scrollableYearDropdown
        yearDropdownItemNumber={100}
        placeholderText="Select date of birth"
        className="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
      />
      {error && <p className="text-sm text-red-400">{error}</p>}
      {age !== null && (
        <div className="flex items-center gap-2 text-sm">
          <span className="text-gray-400">Age: {age} years</span>
          <span className="px-2 py-1 bg-blue-600 text-white rounded text-xs">
            {passengerType}
          </span>
        </div>
      )}
    </div>
  );
}
```

#### Step 3: Create Fare Breakdown Component (3 hours)

**File:** `booking_system_frontend/src/components/bookings/FareBreakdown.tsx`
```typescript
import { FareBreakdown as FareBreakdownType } from '../../types/passenger';
import { formatCurrency } from '../../utils/formatters';

interface FareBreakdownProps {
  fareBreakdown: FareBreakdownType;
  passengerType: string;
}

export function FareBreakdown({ fareBreakdown, passengerType }: FareBreakdownProps) {
  const { base_fare, discount_percentage, discount_amount, final_fare } = fareBreakdown;

  return (
    <div className="bg-gray-800 rounded-lg p-4 space-y-3">
      <h3 className="text-lg font-semibold text-white mb-3">Fare Breakdown</h3>
      
      <div className="space-y-2">
        <div className="flex justify-between text-gray-300">
          <span>Base Fare ({passengerType})</span>
          <span>{formatCurrency(base_fare)}</span>
        </div>
        
        {discount_percentage > 0 && (
          <>
            <div className="flex justify-between text-green-400">
              <span>Discount ({discount_percentage}%)</span>
              <span>- {formatCurrency(discount_amount)}</span>
            </div>
            <div className="border-t border-gray-700 pt-2" />
          </>
        )}
        
        <div className="flex justify-between text-xl font-bold text-white">
          <span>Total Amount</span>
          <span>{formatCurrency(final_fare)}</span>
        </div>
      </div>
      
      {discount_percentage === 100 && (
        <div className="bg-green-900/30 border border-green-700 rounded p-3 text-sm text-green-300">
          🎉 Infant travels free! No seat allocation required.
        </div>
      )}
    </div>
  );
}
```

#### Step 4: Rewrite Booking Modal (8 hours)

**File:** `booking_system_frontend/src/components/bookings/BookingModal.tsx`
```typescript
import { useState } from 'react';
import { Modal } from '../common/Modal';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { DateOfBirthPicker } from './DateOfBirthPicker';
import { FareBreakdown } from './FareBreakdown';
import { useBooking } from '../../hooks/useBooking';
import { useUser } from '../../hooks/useUser';
import { Flight, BookingRequest } from '../../types';
import { validateName, calculateAge, getPassengerType, formatDateForAPI } from '../../services/validation';
import { PASSENGER_RULES } from '../../types/passenger';

interface BookingModalProps {
  isOpen: boolean;
  onClose: () => void;
  flight: Flight;
  onSuccess: () => void;
}

export function BookingModal({ isOpen, onClose, flight, onSuccess }: BookingModalProps) {
  const { user } = useUser();
  const { bookFlight, loading } = useBooking();
  
  const [passengerName, setPassengerName] = useState('');
  const [dateOfBirth, setDateOfBirth] = useState<Date | null>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});

  const calculateFare = () => {
    if (!dateOfBirth) return null;
    
    const age = calculateAge(formatDateForAPI(dateOfBirth));
    const passengerType = getPassengerType(age);
    const rules = PASSENGER_RULES[passengerType];
    
    const baseFare = flight.price;
    const discountAmount = (baseFare * rules.discount) / 100;
    const finalFare = baseFare - discountAmount;
    
    return {
      base_fare: baseFare,
      discount_percentage: rules.discount,
      discount_amount: discountAmount,
      final_fare: finalFare,
      passenger_type: passengerType,
      passenger_age: age,
      seat_required: rules.seatRequired,
    };
  };

  const fareInfo = calculateFare();

  const validateForm = () => {
    const newErrors: Record<string, string> = {};
    
    if (!validateName(passengerName)) {
      newErrors.passengerName = 'Name must be at least 2 characters';
    }
    
    if (!dateOfBirth) {
      newErrors.dateOfBirth = 'Date of birth is required';
    }
    
    if (fareInfo?.passenger_type === 'infant' && !user) {
      newErrors.general = 'Infant must travel with an adult. Please identify yourself first.';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm() || !user || !dateOfBirth) return;
    
    const bookingRequest: BookingRequest = {
      user_id: user.user_id,
      flight_id: flight.flight_id,
      passenger_name: passengerName.trim(),
      passenger_dob: formatDateForAPI(dateOfBirth),
    };
    
    const result = await bookFlight(bookingRequest);
    
    if (result) {
      onSuccess();
      onClose();
      resetForm();
    }
  };

  const resetForm = () => {
    setPassengerName('');
    setDateOfBirth(null);
    setErrors({});
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Book Flight">
      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Flight Details */}
        <div className="bg-gray-800 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-white mb-2">
            {flight.origin} → {flight.destination}
          </h3>
          <p className="text-gray-400 text-sm">
            Flight {flight.flight_number} • {new Date(flight.departure_time).toLocaleString()}
          </p>
        </div>

        {/* Passenger Details */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-white">Passenger Details</h3>
          
          <Input
            label="Passenger Name"
            value={passengerName}
            onChange={(e) => setPassengerName(e.target.value)}
            placeholder="Enter full name as per ID"
            error={errors.passengerName}
            required
          />
          
          <DateOfBirthPicker
            value={dateOfBirth}
            onChange={setDateOfBirth}
            error={errors.dateOfBirth}
          />
        </div>

        {/* Fare Breakdown */}
        {fareInfo && (
          <FareBreakdown
            fareBreakdown={{
              base_fare: fareInfo.base_fare,
              discount_percentage: fareInfo.discount_percentage,
              discount_amount: fareInfo.discount_amount,
              final_fare: fareInfo.final_fare,
            }}
            passengerType={PASSENGER_RULES[fareInfo.passenger_type].label}
          />
        )}

        {/* Error Message */}
        {errors.general && (
          <div className="bg-red-900/30 border border-red-700 rounded p-3 text-sm text-red-300">
            {errors.general}
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-3">
          <Button
            type="button"
            variant="secondary"
            onClick={onClose}
            disabled={loading}
            className="flex-1"
          >
            Cancel
          </Button>
          <Button
            type="submit"
            disabled={loading || !fareInfo}
            className="flex-1"
          >
            {loading ? 'Booking...' : `Book for ${fareInfo ? `₹${fareInfo.final_fare}` : '...'}`}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
```

---

### Day 3-4: Seat Selection UI (16 hours)

#### Step 1: Create Seat Map Data Structure (2 hours)

**File:** `booking_system_frontend/src/types/seat.ts`
```typescript
export type SeatType = 'window' | 'middle' | 'aisle';
export type SeatClass = 'economy' | 'premium' | 'business';
export type SeatStatus = 'available' | 'occupied' | 'selected';

export interface Seat {
  id: string;
  row: number;
  column: string;
  type: SeatType;
  class: SeatClass;
  status: SeatStatus;
  price: number; // Extra charge
}

export interface SeatMap {
  rows: number;
  columns: string[];
  seats: Seat[];
}

export const SEAT_PRICING = {
  economy: 0,
  premium: 500,
  business: 1500,
} as const;

export const SEAT_LAYOUT = {
  economy: { rows: [1, 20], columns: ['A', 'B', 'C', 'D', 'E', 'F'] },
  premium: { rows: [21, 25], columns: ['A', 'B', 'C', 'D', 'E', 'F'] },
  business: { rows: [26, 30], columns: ['A', 'B', 'C', 'D'] },
} as const;
```

#### Step 2: Create Seat Component (4 hours)

**File:** `booking_system_frontend/src/components/flights/Seat.tsx`
```typescript
import { Seat as SeatType } from '../../types/seat';
import { motion } from 'framer-motion';

interface SeatProps {
  seat: SeatType;
  onSelect: (seat: SeatType) => void;
  disabled?: boolean;
}

export function Seat({ seat, onSelect, disabled }: SeatProps) {
  const getStatusColor = () => {
    switch (seat.status) {
      case 'available':
        return 'bg-green-600 hover:bg-green-500';
      case 'occupied':
        return 'bg-gray-600 cursor-not-allowed';
      case 'selected':
        return 'bg-blue-600 ring-2 ring-blue-400';
      default:
        return 'bg-gray-600';
    }
  };

  const getClassBorder = () => {
    switch (seat.class) {
      case 'business':
        return 'border-2 border-yellow-500';
      case 'premium':
        return 'border-2 border-purple-500';
      default:
        return '';
    }
  };

  const handleClick = () => {
    if (seat.status === 'available' && !disabled) {
      onSelect(seat);
    }
  };

  return (
    <motion.button
      whileHover={seat.status === 'available' ? { scale: 1.1 } : {}}
      whileTap={seat.status === 'available' ? { scale: 0.95 } : {}}
      onClick={handleClick}
      disabled={seat.status === 'occupied' || disabled}
      className={`
        w-10 h-10 rounded-lg flex items-center justify-center text-xs font-semibold
        transition-all duration-200
        ${getStatusColor()}
        ${getClassBorder()}
        ${seat.status === 'occupied' ? 'opacity-50' : ''}
      `}
      title={`${seat.row}${seat.column} - ${seat.class} - ${seat.type} - ₹${seat.price}`}
    >
      {seat.column}
    </motion.button>
  );
}
```

#### Step 3: Create Seat Map Component (6 hours)

**File:** `booking_system_frontend/src/components/flights/SeatMap.tsx`
```typescript
import { useState, useEffect } from 'react';
import { Seat } from './Seat';
import { Seat as SeatType, SeatMap as SeatMapType, SEAT_LAYOUT, SEAT_PRICING } from '../../types/seat';
import { Button } from '../common/Button';

interface SeatMapProps {
  flightId: number;
  onSeatSelect: (seat: SeatType | null) => void;
  selectedSeat: SeatType | null;
}

export function SeatMap({ flightId, onSeatSelect, selectedSeat }: SeatMapProps) {
  const [seatMap, setSeatMap] = useState<SeatMapType | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Generate seat map (in production, fetch from API)
    const generateSeatMap = (): SeatMapType => {
      const seats: SeatType[] = [];
      
      // Generate economy seats
      for (let row = SEAT_LAYOUT.economy.rows[0]; row <= SEAT_LAYOUT.economy.rows[1]; row++) {
        SEAT_LAYOUT.economy.columns.forEach((col, index) => {
          const type: SeatType = index === 0 || index === 5 ? 'window' : index === 2 || index === 3 ? 'aisle' : 'middle';
          seats.push({
            id: `${row}${col}`,
            row,
            column: col,
            type,
            class: 'economy',
            status: Math.random() > 0.7 ? 'occupied' : 'available',
            price: SEAT_PRICING.economy,
          });
        });
      }
      
      // Generate premium seats
      for (let row = SEAT_LAYOUT.premium.rows[0]; row <= SEAT_LAYOUT.premium.rows[1]; row++) {
        SEAT_LAYOUT.premium.columns.forEach((col, index) => {
          const type: SeatType = index === 0 || index === 5 ? 'window' : index === 2 || index === 3 ? 'aisle' : 'middle';
          seats.push({
            id: `${row}${col}`,
            row,
            column: col,
            type,
            class: 'premium',
            status: Math.random() > 0.6 ? 'occupied' : 'available',
            price: SEAT_PRICING.premium,
          });
        });
      }
      
      // Generate business seats
      for (let row = SEAT_LAYOUT.business.rows[0]; row <= SEAT_LAYOUT.business.rows[1]; row++) {
        SEAT_LAYOUT.business.columns.forEach((col, index) => {
          const type: SeatType = index === 0 || index === 3 ? 'window' : 'aisle';
          seats.push({
            id: `${row}${col}`,
            row,
            column: col,
            type,
            class: 'business',
            status: Math.random() > 0.5 ? 'occupied' : 'available',
            price: SEAT_PRICING.business,
          });
        });
      }
      
      return {
        rows: 30,
        columns: ['A', 'B', 'C', 'D', 'E', 'F'],
        seats,
      };
    };

    setTimeout(() => {
      setSeatMap(generateSeatMap());
      setLoading(false);
    }, 500);
  }, [flightId]);

  const handleSeatSelect = (seat: SeatType) => {
    if (selectedSeat?.id === seat.id) {
      onSeatSelect(null);
    } else {
      onSeatSelect(seat);
    }
  };

  const getSeatsByRow = (row: number) => {
    return seatMap?.seats.filter(s => s.row === row) || [];
  };

  if (loading) {
    return <div className="text-center py-8 text-gray-400">Loading seat map...</div>;
  }

  if (!seatMap) {
    return <div className="text-center py-8 text-red-400">Failed to load seat map</div>;
  }

  return (
    <div className="space-y-6">
      {/* Legend */}
      <div className="flex flex-wrap gap-4 justify-center text-sm">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 bg-green-600 rounded"></div>
          <span className="text-gray-300">Available</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 bg-blue-600 rounded"></div>
          <span className="text-gray-300">Selected</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 bg-gray-600 rounded"></div>
          <span className="text-gray-300">Occupied</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 bg-green-600 border-2 border-purple-500 rounded"></div>
          <span className="text-gray-300">Premium (+₹500)</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 bg-green-600 border-2 border-yellow-500 rounded"></div>
          <span className="text-gray-300">Business (+₹1500)</span>
        </div>
      </div>

      {/* Seat Map */}
      <div className="bg-gray-800 rounded-lg p-6 overflow-x-auto">
        <div className="min-w-max space-y-2">
          {/* Column Headers */}
          <div className="flex gap-2 justify-center mb-4">
            <div className="w-10"></div>
            {SEAT_LAYOUT.economy.columns.map(col => (
              <div key={col} className="w-10 text-center text-gray-400 text-sm font-semibold">
                {col}
              </div>
            ))}
          </div>

          {/* Rows */}
          {Array.from({ length: seatMap.rows }, (_, i) => i + 1).map(row => (
            <div key={row} className="flex gap-2 justify-center items-center">
              <div className="w-10 text-center text-gray-400 text-sm font-semibold">
                {row}
              </div>
              {getSeatsByRow(row).map(seat => (
                <Seat
                  key={seat.id}
                  seat={{
                    ...seat,
                    status: selectedSeat?.id === seat.id ? 'selected' : seat.status,
                  }}
                  onSelect={handleSeatSelect}
                />
              ))}
            </div>
          ))}
        </div>
      </div>

      {/* Selected Seat Info */}
      {selectedSeat && (
        <div className="bg-blue-900/30 border border-blue-700 rounded-lg p-4">
          <h4 className="text-white font-semibold mb-2">Selected Seat</h4>
          <div className="grid grid-cols-2 gap-2 text-sm">
            <div className="text-gray-400">Seat Number:</div>
            <div className="text-white font-semibold">{selectedSeat.row}{selectedSeat.column}</div>
            <div className="text-gray-400">Class:</div>
            <div className="text-white capitalize">{selectedSeat.class}</div>
            <div className="text-gray-400">Type:</div>
            <div className="text-white capitalize">{selectedSeat.type}</div>
            <div className="text-gray-400">Extra Charge:</div>
            <div className="text-white font-semibold">₹{selectedSeat.price}</div>
          </div>
        </div>
      )}
    </div>
  );
}
```

#### Step 4: Integrate Seat Selection into Booking Flow (4 hours)

Update `BookingModal.tsx` to include seat selection step.

---

### Day 5: Flight Filters & Sorting (8 hours)

**File:** `booking_system_frontend/src/components/flights/FlightFilters.tsx`
```typescript
import { useState } from 'react';
import { Input } from '../common/Input';

export interface FilterOptions {
  priceRange: [number, number];
  stops: 'all' | 'non-stop' | '1-stop' | '2-stop';
  departureTime: 'all' | 'morning' | 'afternoon' | 'evening' | 'night';
  sortBy: 'price-low' | 'price-high' | 'duration' | 'departure';
}

interface FlightFiltersProps {
  filters: FilterOptions;
  onFilterChange: (filters: FilterOptions) => void;
}

export function FlightFilters({ filters, onFilterChange }: FlightFiltersProps) {
  const updateFilter = (key: keyof FilterOptions, value: any) => {
    onFilterChange({ ...filters, [key]: value });
  };

  return (
    <div className="bg-gray-800 rounded-lg p-6 space-y-6">
      <h3 className="text-xl font-bold text-white">Filters</h3>

      {/* Price Range */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-2">
          Price Range
        </label>
        <div className="space-y-2">
          <input
            type="range"
            min="0"
            max="50000"
            step="1000"
            value={filters.priceRange[1]}
            onChange={(e) => updateFilter('priceRange', [0, parseInt(e.target.value)])}
            className="w-full"
          />
          <div className="flex justify-between text-sm text-gray-400">
            <span>₹0</span>
            <span>₹{filters.priceRange[1].toLocaleString()}</span>
          </div>
        </div>
      </div>

      {/* Stops */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-2">
          Stops
        </label>
        <div className="space-y-2">
          {(['all', 'non-stop', '1-stop', '2-stop'] as const).map(option => (
            <label key={option} className="flex items-center gap-2 cursor-pointer">
              <input
                type="radio"
                name="stops"
                value={option}
                checked={filters.stops === option}
                onChange={(e) => updateFilter('stops', e.target.value)}
                className="text-blue-600"
              />
              <span className="text-gray-300 capitalize">{option.replace('-', ' ')}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Departure Time */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-2">
          Departure Time
        </label>
        <div className="space-y-2">
          {(['all', 'morning', 'afternoon', 'evening', 'night'] as const).map(option => (
            <label key={option} className="flex items-center gap-2 cursor-pointer">
              <input
                type="radio"
                name="departureTime"
                value={option}
                checked={filters.departureTime === option}
                onChange={(e) => updateFilter('departureTime', e.target.value)}
                className="text-blue-600"
              />
              <span className="text-gray-300 capitalize">{option}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Sort By */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-2">
          Sort By
        </label>
        <select
          value={filters.sortBy}
          onChange={(e) => updateFilter('sortBy', e.target.value)}
          className="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white"
        >
          <option value="price-low">Price: Low to High</option>
          <option value="price-high">Price: High to Low</option>
          <option value="duration">Fastest First</option>
          <option value="departure">Earliest Departure</option>
        </select>
      </div>

      {/* Reset Button */}
      <button
        onClick={() => onFilterChange({
          priceRange: [0, 50000],
          stops: 'all',
          departureTime: 'all',
          sortBy: 'price-low',
        })}
        className="w-full px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition-colors"
      >
        Reset Filters
      </button>
    </div>
  );
}
```

---

## WEEK 2: HIGH PRIORITY FEATURES (Part 2)

### Day 6-7: Passenger Validation (16 hours)

**File:** `booking_system_frontend/src/services/validation.ts`
```typescript
// Email validation
export function validateEmail(email: string): boolean {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
}

// Name validation
export function validateName(name: string): boolean {
  const nameRegex = /^[a-zA-Z\s]{2,50}$/;
  return nameRegex.test(name.trim());
}

// Phone validation (Indian format)
export function validatePhone(phone: string): boolean {
  const phoneRegex = /^[6-9]\d{9}$/;
  return phoneRegex.test(phone.replace(/\s/g, ''));
}

// Age validation
export function validateAge(age: number, minAge: number = 0, maxAge: number = 120): boolean {
  return age >= minAge && age <= maxAge;
}

// Passport validation (basic)
export function validatePassport(passport: string): boolean {
  const passportRegex = /^[A-Z]{1}[0-9]{7}$/;
  return passportRegex.test(passport.toUpperCase());
}

// Aadhaar validation
export function validateAadhaar(aadhaar: string): boolean {
  const aadhaarRegex = /^\d{12}$/;
  return aadhaarRegex.test(aadhaar.replace(/\s/g, ''));
}

// Date of birth validation
export function validateDateOfBirth(dob: string): boolean {
  const date = new Date(dob);
  const now = new Date();
  return date < now && date > new Date('1900-01-01');
}

// Calculate age from DOB
export function calculateAge(dob: string): number {
  const birthDate = new Date(dob);
  const today = new Date();
  let age = today.getFullYear() - birthDate.getFullYear();
  const monthDiff = today.getMonth() - birthDate.getMonth();
  
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
    age--;
  }
  
  return age;
}

// Get passenger type from age
export function getPassengerType(age: number): PassengerType {
  if (age <= 3) return 'infant';
  if (age <= 8) return 'child';
  if (age <= 12) return 'kid';
  if (age <= 60) return 'adult';
  return 'senior';
}

// Format date for API (YYYY-MM-DD)
export function formatDateForAPI(date: Date): string {
  return date.toISOString().split('T')[0];
}

// Validate infant with adult
export function validateInfantWithAdult(passengers: PassengerInfo[]): boolean {
  const infants = passengers.filter(p => p.passenger_type === 'infant');
  const adults = passengers.filter(p => p.passenger_type === 'adult' || p.passenger_type === 'senior');
  
  // Each infant must have at least one adult
  return infants.length <= adults.length;
}
```

---

### Day 8-10: IBM Carbon Design System (24 hours)

This is a major UI transformation. See separate implementation guide in Phase 3.

---

## Summary of Week 1-2 Deliverables

✅ **Infant Booking Frontend** - Complete integration with backend  
✅ **Seat Selection UI** - Professional seat map with pricing  
✅ **Flight Filters** - Price, stops, time, airline filters  
✅ **Passenger Validation** - Comprehensive validation suite  
✅ **IBM Carbon Design** - Enterprise UI transformation  

**Total Estimated Time:** 80 hours (2 weeks full-time)

---

## Next Document

See `plans/10-medium-priority-features.md` for:
- Modify Booking Feature
- Payment Page
- Booking History Dashboard
- E-ticket PDF Download
- Fare Breakdown

// Made with Bob