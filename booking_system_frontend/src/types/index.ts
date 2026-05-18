// API Data Models matching backend schemas

export interface SeatClass {
  seat_class_id: number;
  flight_id: number;
  class_type: 'economy' | 'business' | 'galaxium';
  price: number;
  seats_available: number;
  total_seats: number;
}

export interface Flight {
  flight_id: number;
  origin: string;
  destination: string;
  departure_time: string;
  arrival_time: string;
  price: number;
  seats_available: number;
  seat_classes: SeatClass[];
}

export interface BookingPassenger {
  passenger_id: number;
  booking_id: number;
  passenger_name: string;
  passenger_type: 'infant' | 'child' | 'kids' | 'adult' | 'senior';
  passenger_age: number;
  passenger_dob: string;
  seat_required: number;
  base_fare: number;
  discount_percentage: number;
  discount_amount: number;
  final_fare: number;
}

export interface Booking {
  booking_id: number;
  user_id: number;
  flight_id: number;
  seat_class_id: number;
  status: 'confirmed' | 'cancelled' | 'completed';
  booking_time: string;
  cancellation_time?: string | null; // ISO timestamp when booking was cancelled
  total_passengers: number;
  total_fare: number;
  seats_consumed: number;
  passengers: BookingPassenger[];
  // Passenger metadata (age-based fare system)
  passenger_name: string;
  passenger_type: 'infant' | 'child' | 'kids' | 'adult' | 'senior';
  passenger_age: number;
  passenger_dob: string;
  seat_required: number; // 1=Yes, 0=No
  // Fare breakdown
  base_fare: number;
  discount_percentage: number;
  discount_amount: number;
  final_fare: number;
}

export interface User {
  user_id: number;
  name: string;
  email: string;
}

// Request/Response types
export interface BookingRequest {
  user_id: number;
  name: string;
  flight_id: number;
  seat_class_id: number;
  // Passenger metadata (required for age-based fare system)
  passenger_name: string;
  passenger_dob: string; // ISO format YYYY-MM-DD
}

export interface MultiPassengerBookingRequest {
  user_id: number;
  name: string;
  flight_id: number;
  seat_class_id: number;
  passengers: Array<{
    passenger_name: string;
    passenger_dob: string;
  }>;
}

export interface MultiPassengerBooking {
  booking_id: number;
  user_id: number;
  flight_id: number;
  seat_class_id: number;
  status: 'confirmed' | 'cancelled' | 'completed';
  booking_time: string;
  cancellation_time?: string | null;
  total_passengers: number;
  total_fare: number;
  seats_consumed: number;
  passengers: BookingPassenger[];
}

export interface UserRegistration {
  name: string;
  email: string;
}

export interface ErrorResponse {
  success: false;
  error: string;
  error_code: string;
  details?: string;
}

// Extended types for UI
export interface BookingWithFlight extends Booking {
  flight?: Flight;
  seat_class?: SeatClass;
}

export interface FlightFilters {
  origin?: string;
  destination?: string;
  minPrice?: number;
  maxPrice?: number;
  searchTerm?: string;
}

// User context type
export interface UserContextType {
  user: User | null;
  setUser: (user: User | null) => void;
  logout: () => void;
}

// Made with Bob
