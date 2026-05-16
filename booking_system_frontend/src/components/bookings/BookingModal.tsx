import { useState } from 'react';
import type { Flight, SeatClass, ErrorResponse } from '../../types';
import { Modal, Button, Input } from '../common';
import { Plane, Calendar, Clock, DollarSign, User, Baby, Users } from 'lucide-react';
import { formatCurrency, formatDate, calculateDuration } from '../../utils/formatters';
import { bookFlight, isErrorResponse } from '../../services/api';
import { useUser } from '../../hooks/useUser';
import toast from 'react-hot-toast';

interface BookingModalProps {
  isOpen: boolean;
  onClose: () => void;
  flight: Flight | null;
  selectedClass: SeatClass | null;
  onSuccess: () => void;
}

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

// Age category labels and discount info
const AGE_CATEGORIES = {
  infant: { label: 'Infant (0-3 years)', discount: 100, seatRequired: false, icon: '👶' },
  child: { label: 'Child (4-7 years)', discount: 30, seatRequired: true, icon: '🧒' },
  kids: { label: 'Kids (8-11 years)', discount: 0, seatRequired: true, icon: '👦' },
  adult: { label: 'Adult (12-59 years)', discount: 0, seatRequired: true, icon: '👤' },
  senior: { label: 'Senior (60+ years)', discount: 20, seatRequired: true, icon: '👴' }
};

export const BookingModal = ({ isOpen, onClose, flight, selectedClass, onSuccess }: BookingModalProps) => {
  const { user } = useUser();
  const [isLoading, setIsLoading] = useState(false);
  const [passengerName, setPassengerName] = useState('');
  const [passengerDob, setPassengerDob] = useState('');

  if (!flight || !selectedClass) return null;

  // Calculate passenger age and type from DOB
  const calculateAgeAndType = (dob: string): { age: number; type: keyof typeof AGE_CATEGORIES } | null => {
    if (!dob) return null;
    
    const birthDate = new Date(dob);
    const today = new Date();
    const ageInYears = (today.getTime() - birthDate.getTime()) / (365.25 * 24 * 60 * 60 * 1000);
    
    if (ageInYears < 0) return null;
    
    if (ageInYears < 4) return { age: Math.floor(ageInYears), type: 'infant' };
    if (ageInYears < 8) return { age: Math.floor(ageInYears), type: 'child' };
    if (ageInYears < 12) return { age: Math.floor(ageInYears), type: 'kids' };
    if (ageInYears < 60) return { age: Math.floor(ageInYears), type: 'adult' };
    return { age: Math.floor(ageInYears), type: 'senior' };
  };

  const passengerInfo = calculateAgeAndType(passengerDob);
  const passengerType = passengerInfo?.type;
  const passengerAge = passengerInfo?.age;

  // Calculate fare based on passenger type
  const calculateFare = () => {
    if (!passengerType) return { base: selectedClass.price, discount: 0, final: selectedClass.price };
    
    const category = AGE_CATEGORIES[passengerType];
    const discountAmount = Math.floor(selectedClass.price * (category.discount / 100));
    const finalFare = selectedClass.price - discountAmount;
    
    return {
      base: selectedClass.price,
      discount: discountAmount,
      discountPct: category.discount,
      final: finalFare,
      seatRequired: category.seatRequired
    };
  };

  const fareBreakdown = calculateFare();

  const handleConfirmBooking = async () => {
    if (!user) {
      toast.error('Please sign in to book a flight');
      return;
    }

    // Validate passenger name
    if (!passengerName.trim()) {
      toast.error('Please enter passenger name');
      return;
    }

    // Validate date of birth
    if (!passengerDob) {
      toast.error('Please enter passenger date of birth');
      return;
    }

    // Validate age calculation
    if (!passengerInfo) {
      toast.error('Invalid date of birth');
      return;
    }

    // Check if DOB is in future
    const birthDate = new Date(passengerDob);
    if (birthDate > new Date()) {
      toast.error('Date of birth cannot be in the future');
      return;
    }

    // Validate infant requires adult
    if (passengerType === 'infant') {
      // For now, we assume the user making the booking is the adult
      // In a multi-passenger system, this would check all passengers
      console.log('Infant will travel with adult passenger');
    }

    setIsLoading(true);

    try {
      const result = await bookFlight({
        user_id: user.user_id,
        name: user.name,
        flight_id: flight.flight_id,
        seat_class_id: selectedClass.seat_class_id,
        passenger_name: passengerName,
        passenger_dob: passengerDob,
      });

      if (isErrorResponse(result)) {
        toast.error(result.details || result.error);
        return;
      }

      toast.success('Flight booked successfully!');
      onSuccess();
      onClose();
      // Reset form
      setPassengerName('');
      setPassengerDob('');
    } catch (error) {
      const err = error as ErrorResponse;
      toast.error(err.details || err.error || 'Failed to book flight');
    } finally {
      setIsLoading(false);
    }
  };

  const benefits = CLASS_BENEFITS[selectedClass.class_type] || [];

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Confirm Your Booking"
      size="md"
    >
      <div className="space-y-6">
        {/* Flight Summary */}
        <div className="glass-card p-4 bg-white/5">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-lg bg-cosmic-gradient">
              <Plane className="text-white" size={24} />
            </div>
            <div>
              <h3 className="text-xl font-bold text-star-white">
                {flight.origin} → {flight.destination}
              </h3>
              <p className="text-sm text-star-white/60">
                Flight #{flight.flight_id}
              </p>
            </div>
          </div>

          <div className="space-y-3">
            {/* Departure */}
            <div className="flex items-start gap-3">
              <Calendar className="text-cosmic-purple mt-1" size={20} />
              <div>
                <p className="text-xs text-star-white/60">Departure</p>
                <p className="text-star-white font-medium">
                  {formatDate(flight.departure_time)}
                </p>
              </div>
            </div>

            {/* Arrival */}
            <div className="flex items-start gap-3">
              <Calendar className="text-cosmic-purple mt-1" size={20} />
              <div>
                <p className="text-xs text-star-white/60">Arrival</p>
                <p className="text-star-white font-medium">
                  {formatDate(flight.arrival_time)}
                </p>
              </div>
            </div>

            {/* Duration */}
            <div className="flex items-start gap-3">
              <Clock className="text-cosmic-purple mt-1" size={20} />
              <div>
                <p className="text-xs text-star-white/60">Duration</p>
                <p className="text-star-white font-medium">
                  {calculateDuration(flight.departure_time, flight.arrival_time)}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Selected Class */}
        <div className="glass-card p-4 bg-white/5">
          <h4 className="text-sm font-semibold text-star-white mb-3">
            Selected Class
          </h4>
          <div className="mb-3">
            <span className="text-2xl font-bold uppercase tracking-wide text-star-white">
              {selectedClass.class_type === 'economy' && '💺'} 
              {selectedClass.class_type === 'business' && '💼'} 
              {selectedClass.class_type === 'galaxium' && '⭐'} 
              {' '}{selectedClass.class_type}
            </span>
          </div>
          {benefits.length > 0 && (
            <div>
              <p className="text-xs text-star-white/60 mb-2">Your experience includes:</p>
              <ul className="space-y-1">
                {benefits.map((benefit, i) => (
                  <li key={i} className="text-sm text-star-white/80">
                    ✓ {benefit}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Booking User Info */}
        {user && (
          <div className="glass-card p-4 bg-white/5">
            <h4 className="text-sm font-semibold text-star-white mb-2">
              Booking Made By
            </h4>
            <p className="text-star-white">{user.name}</p>
            <p className="text-star-white/60 text-sm">{user.email}</p>
          </div>
        )}

        {/* Passenger Information Form */}
        <div className="glass-card p-4 bg-white/5">
          <div className="flex items-center gap-2 mb-4">
            <Users className="text-cosmic-purple" size={20} />
            <h4 className="text-sm font-semibold text-star-white">
              Passenger Details
            </h4>
          </div>
          
          <div className="space-y-4">
            <Input
              label="Passenger Name"
              value={passengerName}
              onChange={(e) => setPassengerName(e.target.value)}
              placeholder="Enter full name as per ID"
              required
            />
            
            <Input
              label="Date of Birth"
              type="date"
              value={passengerDob}
              onChange={(e) => setPassengerDob(e.target.value)}
              max={new Date().toISOString().split('T')[0]}
              required
            />

            {/* Age Category Display */}
            {passengerType && (
              <div className="p-3 rounded-lg bg-cosmic-purple/10 border border-cosmic-purple/20">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-2xl">{AGE_CATEGORIES[passengerType].icon}</span>
                  <div>
                    <p className="text-sm font-semibold text-star-white">
                      {AGE_CATEGORIES[passengerType].label}
                    </p>
                    <p className="text-xs text-star-white/60">
                      Age: {passengerAge} years
                    </p>
                  </div>
                </div>
                
                {/* Discount Badge */}
                {AGE_CATEGORIES[passengerType].discount > 0 && (
                  <div className="mt-2 px-2 py-1 rounded bg-alien-green/20 border border-alien-green/30">
                    <p className="text-xs font-medium text-alien-green">
                      ✓ {AGE_CATEGORIES[passengerType].discount}% Discount Applied
                    </p>
                  </div>
                )}
                
                {/* Seat Status */}
                <div className="mt-2 flex items-center gap-2 text-xs text-star-white/60">
                  {AGE_CATEGORIES[passengerType].seatRequired ? (
                    <>
                      <span className="w-2 h-2 rounded-full bg-alien-green"></span>
                      Seat Required
                    </>
                  ) : (
                    <>
                      <span className="w-2 h-2 rounded-full bg-yellow-500"></span>
                      No Seat Required (Travels on Adult's Lap)
                    </>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Fare Breakdown */}
        <div className="glass-card p-4 bg-cosmic-gradient">
          <h4 className="text-white font-semibold mb-3">Fare Breakdown</h4>
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-white/80">Base Fare ({selectedClass.class_type})</span>
              <span className="text-white font-medium">
                {formatCurrency(fareBreakdown.base)}
              </span>
            </div>
            
            {fareBreakdown.discount > 0 && (
              <div className="flex items-center justify-between text-alien-green">
                <span>Discount ({fareBreakdown.discountPct}%)</span>
                <span className="font-medium">
                  - {formatCurrency(fareBreakdown.discount)}
                </span>
              </div>
            )}
            
            <div className="pt-2 border-t border-white/20 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <DollarSign className="text-white" size={24} />
                <span className="text-white font-semibold">Total Price</span>
              </div>
              <span className="text-2xl font-bold text-white">
                {formatCurrency(fareBreakdown.final)}
              </span>
            </div>
            
            {passengerType === 'infant' && (
              <p className="text-xs text-white/60 mt-2">
                ℹ️ Infant fare is free. No seat will be allocated.
              </p>
            )}
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-3">
          <Button
            variant="secondary"
            onClick={onClose}
            disabled={isLoading}
            className="flex-1"
          >
            Cancel
          </Button>
          <Button
            onClick={handleConfirmBooking}
            isLoading={isLoading}
            className="flex-1"
          >
            Confirm Booking
          </Button>
        </div>

        <p className="text-xs text-star-white/60 text-center">
          By confirming, you agree to our terms and conditions
        </p>
      </div>
    </Modal>
  );
};

// Made with Bob
