# Phase 1 Implementation Plan: Foundation & Critical Fixes

**Date:** 2026-05-16  
**Duration:** 2 weeks (40 hours)  
**Priority:** CRITICAL - Must complete before other phases

---

## Overview

Phase 1 focuses on fixing critical issues, updating the frontend to work with the new age-based fare API, and establishing a solid foundation with IBM Carbon Design System.

---

## Complete Folder Structure

```
galaxium-travels/
├── booking_system_backend/          # Backend (Python/FastAPI)
│   ├── db.py                        # Database connection
│   ├── models.py                    # SQLAlchemy models ✅ UPDATED
│   ├── schemas.py                   # Pydantic schemas ✅ UPDATED
│   ├── server.py                    # FastAPI app ✅ FIXED
│   ├── seed.py                      # Database seeding ✅ UPDATED
│   ├── fare_calculator.py           # Fare calculation ✅ NEW
│   ├── requirements.txt             # Python dependencies
│   ├── services/
│   │   ├── __init__.py
│   │   ├── booking.py               # ✅ REWRITTEN
│   │   ├── flight.py
│   │   └── user.py
│   ├── middleware/                  # ⚠️ TO CREATE
│   │   ├── __init__.py
│   │   ├── error_handler.py         # Global error handling
│   │   ├── logging.py               # Request logging
│   │   └── validation.py            # Input validation
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_services.py         # ⚠️ NEEDS UPDATE
│       ├── test_rest.py             # ⚠️ NEEDS UPDATE
│       └── test_fare_calculator.py  # ⚠️ TO CREATE
│
├── booking_system_frontend/         # Frontend (React/TypeScript)
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx                  # ⚠️ NEEDS UPDATE
│   │   ├── index.css                # ⚠️ NEEDS CARBON TOKENS
│   │   ├── types/
│   │   │   ├── index.ts             # ⚠️ CRITICAL UPDATE NEEDED
│   │   │   ├── api.ts               # ⚠️ TO CREATE
│   │   │   └── passenger.ts         # ⚠️ TO CREATE
│   │   ├── services/
│   │   │   ├── api.ts               # ⚠️ NEEDS UPDATE
│   │   │   └── validation.ts        # ⚠️ TO CREATE
│   │   ├── hooks/
│   │   │   ├── useUser.tsx          # ✅ EXISTS
│   │   │   ├── useBooking.tsx       # ⚠️ TO CREATE
│   │   │   ├── useFlight.tsx        # ⚠️ TO CREATE
│   │   │   └── useToast.tsx         # ⚠️ TO CREATE
│   │   ├── components/
│   │   │   ├── common/              # Reusable components
│   │   │   │   ├── Button.tsx       # ⚠️ NEEDS CARBON UPDATE
│   │   │   │   ├── Card.tsx         # ⚠️ NEEDS CARBON UPDATE
│   │   │   │   ├── Input.tsx        # ⚠️ NEEDS CARBON UPDATE
│   │   │   │   ├── Modal.tsx        # ⚠️ NEEDS CARBON UPDATE
│   │   │   │   ├── LoadingSpinner.tsx
│   │   │   │   ├── Skeleton.tsx     # ⚠️ TO CREATE
│   │   │   │   ├── ErrorBoundary.tsx # ⚠️ TO CREATE
│   │   │   │   ├── Toast.tsx        # ⚠️ TO CREATE
│   │   │   │   └── index.ts
│   │   │   ├── layout/
│   │   │   │   ├── Header.tsx       # ⚠️ NEEDS CARBON UPDATE
│   │   │   │   ├── Footer.tsx       # ⚠️ NEEDS CARBON UPDATE
│   │   │   │   └── Layout.tsx
│   │   │   ├── flights/
│   │   │   │   ├── FlightCard.tsx   # ⚠️ NEEDS UPDATE
│   │   │   │   ├── FlightList.tsx   # ⚠️ TO CREATE
│   │   │   │   └── FlightFilters.tsx # ⚠️ TO CREATE
│   │   │   ├── bookings/
│   │   │   │   ├── BookingCard.tsx  # ⚠️ NEEDS UPDATE
│   │   │   │   ├── BookingModal.tsx # ⚠️ CRITICAL REWRITE
│   │   │   │   ├── PassengerForm.tsx # ⚠️ TO CREATE
│   │   │   │   ├── FareBreakdown.tsx # ⚠️ TO CREATE
│   │   │   │   └── DateOfBirthPicker.tsx # ⚠️ TO CREATE
│   │   │   └── user/
│   │   │       └── UserIdentification.tsx
│   │   ├── pages/
│   │   │   ├── Home.tsx
│   │   │   ├── Flights.tsx          # ⚠️ NEEDS UPDATE
│   │   │   └── MyBookings.tsx       # ⚠️ NEEDS UPDATE
│   │   └── utils/
│   │       ├── formatters.ts
│   │       ├── validators.ts        # ⚠️ TO CREATE
│   │       └── constants.ts         # ⚠️ TO CREATE
│   ├── package.json                 # ⚠️ NEEDS NEW DEPS
│   └── tailwind.config.js           # ⚠️ NEEDS CARBON TOKENS
│
├── plans/                           # Documentation
│   ├── 01-seat-classes-implementation-plan.md
│   ├── 02-database-migration-strategy.md
│   ├── 03-ui-ux-design-specifications.md
│   ├── 04-infant-booking-feature.md
│   ├── 05-age-based-fare-system.md
│   ├── 06-premium-ui-redesign.md
│   ├── 07-comprehensive-analysis-and-roadmap.md
│   └── 08-implementation-plan-phase1.md  # THIS FILE
│
└── internal-monologue/              # Development logs
    ├── 2026-05-15_update-readme.md
    ├── 2026-05-16_carbon-design-theme-implementation.md
    ├── 2026-05-16_bug-fixes-eslint-type-safety.md
    └── 2026-05-16_age-based-fare-system-backend-complete.md
```

---

## Step-by-Step Implementation

### Step 1: Backend Error Handling & Logging (4 hours)

**1.1 Create Global Error Handler**

File: `booking_system_backend/middleware/error_handler.py`
```python
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
import logging

logger = logging.getLogger(__name__)

async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "message": "Internal server error"}
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"success": False, "message": "Validation error", "errors": exc.errors()}
    )

async def database_exception_handler(request: Request, exc: SQLAlchemyError):
    """Handle database errors"""
    logger.error(f"Database error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "message": "Database error"}
    )
```

**1.2 Create Logging Middleware**

File: `booking_system_backend/middleware/logging.py`
```python
import logging
import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(f"Request: {request.method} {request.url.path}")
        
        response = await call_next(request)
        
        # Log response
        process_time = time.time() - start_time
        logger.info(f"Response: {response.status_code} ({process_time:.2f}s)")
        
        return response
```

**1.3 Update server.py**

Add middleware and exception handlers:
```python
from middleware.error_handler import (
    global_exception_handler,
    validation_exception_handler,
    database_exception_handler
)
from middleware.logging import LoggingMiddleware

# Add middleware
app.add_middleware(LoggingMiddleware)

# Add exception handlers
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, database_exception_handler)
```

---

### Step 2: Update Frontend TypeScript Types (3 hours)

**2.1 Create Passenger Types**

File: `booking_system_frontend/src/types/passenger.ts`
```typescript
export type PassengerType = 'infant' | 'child' | 'kid' | 'adult' | 'senior';

export interface PassengerInfo {
  passenger_name: string;
  passenger_type: PassengerType;
  passenger_age: number;
  passenger_dob: string; // ISO date string
  seat_required: boolean;
}

export interface FareBreakdown {
  base_fare: number;
  discount_percentage: number;
  discount_amount: number;
  final_fare: number;
}

export const PASSENGER_TYPE_CONFIG = {
  infant: { label: 'Infant', ageRange: '0-3 years', discount: 100 },
  child: { label: 'Child', ageRange: '4-8 years', discount: 30 },
  kid: { label: 'Kid', ageRange: '8-12 years', discount: 20 },
  adult: { label: 'Adult', ageRange: '12-60 years', discount: 0 },
  senior: { label: 'Senior', ageRange: '60+ years', discount: 20 },
} as const;
```

**2.2 Update API Types**

File: `booking_system_frontend/src/types/api.ts`
```typescript
import { PassengerInfo, FareBreakdown } from './passenger';

export interface BookingRequest {
  user_id: number;
  flight_id: number;
  passenger_name: string;
  passenger_dob: string; // ISO date string (YYYY-MM-DD)
}

export interface BookingResponse {
  booking_id: number;
  user_id: number;
  flight_id: number;
  booking_time: string;
  passenger_name: string;
  passenger_type: string;
  passenger_age: number;
  passenger_dob: string;
  seat_required: boolean;
  base_fare: number;
  discount_percentage: number;
  discount_amount: number;
  final_fare: number;
}

export interface ErrorResponse {
  success: false;
  message: string;
  errors?: any[];
}

export type ApiResponse<T> = T | ErrorResponse;

export function isErrorResponse(response: any): response is ErrorResponse {
  return response && response.success === false;
}
```

**2.3 Update Main Types File**

File: `booking_system_frontend/src/types/index.ts`
```typescript
// Re-export all types
export * from './api';
export * from './passenger';

// Existing types (keep these)
export interface User {
  user_id: number;
  name: string;
  email: string;
}

export interface Flight {
  flight_id: number;
  flight_number: string;
  origin: string;
  destination: string;
  departure_time: string;
  arrival_time: string;
  price: number;
  seats_available: number;
}
```

---

### Step 3: Update API Service (3 hours)

**3.1 Update api.ts**

File: `booking_system_frontend/src/services/api.ts`
```typescript
import { 
  Flight, 
  User, 
  BookingRequest, 
  BookingResponse, 
  ErrorResponse,
  ApiResponse,
  isErrorResponse 
} from '../types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080';

// Helper function for API calls
async function apiCall<T>(
  endpoint: string,
  options?: RequestInit
): Promise<ApiResponse<T>> {
  try {
    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    const data = await response.json();

    // Check for error response
    if (isErrorResponse(data)) {
      return data;
    }

    return data as T;
  } catch (error) {
    console.error('API call failed:', error);
    return {
      success: false,
      message: error instanceof Error ? error.message : 'Network error',
    } as ErrorResponse;
  }
}

// Flight APIs
export async function getFlights(): Promise<ApiResponse<Flight[]>> {
  return apiCall<Flight[]>('/flights');
}

export async function getFlight(flightId: number): Promise<ApiResponse<Flight>> {
  return apiCall<Flight>(`/flights/${flightId}`);
}

// User APIs
export async function createUser(name: string, email: string): Promise<ApiResponse<User>> {
  return apiCall<User>('/users', {
    method: 'POST',
    body: JSON.stringify({ name, email }),
  });
}

export async function getUser(userId: number): Promise<ApiResponse<User>> {
  return apiCall<User>(`/users/${userId}`);
}

// Booking APIs (UPDATED)
export async function createBooking(
  booking: BookingRequest
): Promise<ApiResponse<BookingResponse>> {
  return apiCall<BookingResponse>('/book', {
    method: 'POST',
    body: JSON.stringify(booking),
  });
}

export async function getUserBookings(
  userId: number
): Promise<ApiResponse<BookingResponse[]>> {
  return apiCall<BookingResponse[]>(`/bookings/${userId}`);
}

export async function cancelBooking(
  bookingId: number
): Promise<ApiResponse<{ success: boolean; message: string }>> {
  return apiCall(`/bookings/${bookingId}`, {
    method: 'DELETE',
  });
}
```

**3.2 Create Validation Service**

File: `booking_system_frontend/src/services/validation.ts`
```typescript
import { PassengerType } from '../types';

export function validateEmail(email: string): boolean {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
}

export function validateName(name: string): boolean {
  return name.trim().length >= 2;
}

export function validateDateOfBirth(dob: string): boolean {
  const date = new Date(dob);
  const now = new Date();
  return date < now && date > new Date('1900-01-01');
}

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

export function getPassengerType(age: number): PassengerType {
  if (age <= 3) return 'infant';
  if (age <= 8) return 'child';
  if (age <= 12) return 'kid';
  if (age <= 60) return 'adult';
  return 'senior';
}

export function formatDateForAPI(date: Date): string {
  return date.toISOString().split('T')[0]; // YYYY-MM-DD
}
```

---

### Step 4: Install Required Dependencies (1 hour)

**4.1 Backend Dependencies**

File: `booking_system_backend/requirements.txt` (add these):
```
structlog==24.1.0
python-json-logger==2.0.7
```

Run:
```bash
cd booking_system_backend
pip install -r requirements.txt
```

**4.2 Frontend Dependencies**

File: `booking_system_frontend/package.json` (add these):
```json
{
  "dependencies": {
    "react-datepicker": "^4.25.0",
    "react-hook-form": "^7.49.3",
    "zustand": "^4.4.7",
    "framer-motion": "^10.18.0",
    "react-hot-toast": "^2.4.1"
  },
  "devDependencies": {
    "@types/react-datepicker": "^4.19.5"
  }
}
```

Run:
```bash
cd booking_system_frontend
npm install react-datepicker react-hook-form zustand framer-motion react-hot-toast
npm install -D @types/react-datepicker
```

---

### Step 5: Create Reusable Hooks (4 hours)

**5.1 Create useToast Hook**

File: `booking_system_frontend/src/hooks/useToast.tsx`
```typescript
import toast, { Toaster } from 'react-hot-toast';

export function useToast() {
  return {
    success: (message: string) => toast.success(message),
    error: (message: string) => toast.error(message),
    loading: (message: string) => toast.loading(message),
    dismiss: (toastId: string) => toast.dismiss(toastId),
  };
}

export { Toaster };
```

**5.2 Create useBooking Hook**

File: `booking_system_frontend/src/hooks/useBooking.tsx`
```typescript
import { useState } from 'react';
import { createBooking, getUserBookings, cancelBooking } from '../services/api';
import { BookingRequest, BookingResponse, isErrorResponse } from '../types';
import { useToast } from './useToast';

export function useBooking() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const toast = useToast();

  const bookFlight = async (booking: BookingRequest): Promise<BookingResponse | null> => {
    setLoading(true);
    setError(null);

    const result = await createBooking(booking);

    if (isErrorResponse(result)) {
      setError(result.message);
      toast.error(result.message);
      setLoading(false);
      return null;
    }

    toast.success('Booking successful!');
    setLoading(false);
    return result;
  };

  const getBookings = async (userId: number): Promise<BookingResponse[]> => {
    setLoading(true);
    setError(null);

    const result = await getUserBookings(userId);

    if (isErrorResponse(result)) {
      setError(result.message);
      toast.error(result.message);
      setLoading(false);
      return [];
    }

    setLoading(false);
    return result;
  };

  const cancelBookingById = async (bookingId: number): Promise<boolean> => {
    setLoading(true);
    setError(null);

    const result = await cancelBooking(bookingId);

    if (isErrorResponse(result)) {
      setError(result.message);
      toast.error(result.message);
      setLoading(false);
      return false;
    }

    toast.success('Booking cancelled successfully');
    setLoading(false);
    return true;
  };

  return {
    bookFlight,
    getBookings,
    cancelBookingById,
    loading,
    error,
  };
}
```

**5.3 Create useFlight Hook**

File: `booking_system_frontend/src/hooks/useFlight.tsx`
```typescript
import { useState, useEffect } from 'react';
import { getFlights, getFlight } from '../services/api';
import { Flight, isErrorResponse } from '../types';
import { useToast } from './useToast';

export function useFlight(flightId?: number) {
  const [flights, setFlights] = useState<Flight[]>([]);
  const [flight, setFlight] = useState<Flight | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const toast = useToast();

  const fetchFlights = async () => {
    setLoading(true);
    setError(null);

    const result = await getFlights();

    if (isErrorResponse(result)) {
      setError(result.message);
      toast.error(result.message);
      setLoading(false);
      return;
    }

    setFlights(result);
    setLoading(false);
  };

  const fetchFlight = async (id: number) => {
    setLoading(true);
    setError(null);

    const result = await getFlight(id);

    if (isErrorResponse(result)) {
      setError(result.message);
      toast.error(result.message);
      setLoading(false);
      return;
    }

    setFlight(result);
    setLoading(false);
  };

  useEffect(() => {
    if (flightId) {
      fetchFlight(flightId);
    } else {
      fetchFlights();
    }
  }, [flightId]);

  return {
    flights,
    flight,
    loading,
    error,
    refetch: flightId ? () => fetchFlight(flightId) : fetchFlights,
  };
}
```

---

### Step 6: Create Common Components (8 hours)

**6.1 Error Boundary**

File: `booking_system_frontend/src/components/common/ErrorBoundary.tsx`
```typescript
import React, { Component, ErrorInfo, ReactNode } from 'react';

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('Error caught by boundary:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        this.props.fallback || (
          <div className="min-h-screen flex items-center justify-center bg-gray-900">
            <div className="text-center">
              <h1 className="text-4xl font-bold text-white mb-4">
                Oops! Something went wrong
              </h1>
              <p className="text-gray-400 mb-8">
                {this.state.error?.message || 'An unexpected error occurred'}
              </p>
              <button
                onClick={() => window.location.reload()}
                className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
              >
                Reload Page
              </button>
            </div>
          </div>
        )
      );
    }

    return this.props.children;
  }
}
```

**6.2 Skeleton Loader**

File: `booking_system_frontend/src/components/common/Skeleton.tsx`
```typescript
interface SkeletonProps {
  className?: string;
  variant?: 'text' | 'circular' | 'rectangular';
}

export function Skeleton({ className = '', variant = 'rectangular' }: SkeletonProps) {
  const baseClasses = 'animate-pulse bg-gray-700';
  
  const variantClasses = {
    text: 'h-4 rounded',
    circular: 'rounded-full',
    rectangular: 'rounded-lg',
  };

  return (
    <div className={`${baseClasses} ${variantClasses[variant]} ${className}`} />
  );
}

export function FlightCardSkeleton() {
  return (
    <div className="bg-gray-800 rounded-lg p-6 space-y-4">
      <div className="flex justify-between items-start">
        <div className="space-y-2 flex-1">
          <Skeleton className="h-6 w-32" />
          <Skeleton className="h-4 w-48" />
        </div>
        <Skeleton className="h-8 w-24" />
      </div>
      <div className="flex justify-between items-center">
        <Skeleton className="h-4 w-40" />
        <Skeleton className="h-4 w-32" />
      </div>
      <Skeleton className="h-10 w-full" />
    </div>
  );
}

export function BookingCardSkeleton() {
  return (
    <div className="bg-gray-800 rounded-lg p-6 space-y-4">
      <Skeleton className="h-6 w-48" />
      <div className="space-y-2">
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-3/4" />
        <Skeleton className="h-4 w-1/2" />
      </div>
      <div className="flex gap-2">
        <Skeleton className="h-10 flex-1" />
        <Skeleton className="h-10 flex-1" />
      </div>
    </div>
  );
}
```

**6.3 Toast Component**

File: `booking_system_frontend/src/components/common/Toast.tsx`
```typescript
import { Toaster as HotToaster } from 'react-hot-toast';

export function Toast() {
  return (
    <HotToaster
      position="top-right"
      toastOptions={{
        duration: 4000,
        style: {
          background: '#1f2937',
          color: '#fff',
          border: '1px solid #374151',
        },
        success: {
          iconTheme: {
            primary: '#10b981',
            secondary: '#fff',
          },
        },
        error: {
          iconTheme: {
            primary: '#ef4444',
            secondary: '#fff',
          },
        },
      }}
    />
  );
}
```

---

### Step 7: Update App.tsx (2 hours)

File: `booking_system_frontend/src/App.tsx`
```typescript
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ErrorBoundary } from './components/common/ErrorBoundary';
import { Toast } from './components/common/Toast';
import { Layout } from './components/layout/Layout';
import Home from './pages/Home';
import Flights from './pages/Flights';
import MyBookings from './pages/MyBookings';
import './App.css';

function App() {
  return (
    <ErrorBoundary>
      <Router>
        <Toast />
        <Layout>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/flights" element={<Flights />} />
            <Route path="/bookings" element={<MyBookings />} />
          </Routes>
        </Layout>
      </Router>
    </ErrorBoundary>
  );
}

export default App;
```

---

## Testing Checklist

### Backend Tests
- [ ] Test global error handler
- [ ] Test logging middleware
- [ ] Test fare calculator with all passenger types
- [ ] Test booking service with new API
- [ ] Test validation errors

### Frontend Tests
- [ ] Test API service with new types
- [ ] Test validation functions
- [ ] Test custom hooks (useBooking, useFlight)
- [ ] Test error boundary
- [ ] Test skeleton loaders

---

## Deployment Checklist

- [ ] Update .env.example with new variables
- [ ] Update README with new features
- [ ] Update API documentation
- [ ] Run linter and fix issues
- [ ] Run all tests
- [ ] Build production bundle
- [ ] Test in production mode

---

## Success Criteria

✅ Backend error handling implemented  
✅ Frontend types updated for new API  
✅ API service updated  
✅ Custom hooks created  
✅ Common components created  
✅ Error boundary working  
✅ Toast notifications working  
✅ All tests passing  
✅ No TypeScript errors  
✅ No console errors

---

## Next Phase

After Phase 1 completion, proceed to **Phase 2: Core Features** which includes:
- Rewriting booking modal with DOB picker
- Adding fare breakdown display
- Implementing seat selection
- Integrating payment gateway

// Made with Bob