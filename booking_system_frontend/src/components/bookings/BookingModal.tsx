import { useState } from 'react';
import type { Flight, SeatClass, ErrorResponse } from '../../types';
import { Modal, Button, Input } from '../common';
import { Plane, Calendar, Time, Currency, UserMultiple } from '@carbon/icons-react';
import { formatCurrency, formatDate, calculateDuration } from '../../utils/formatters';
import { bookFlight, bookFlightMultiPassenger, isErrorResponse } from '../../services/api';
import { useUser } from '../../hooks/useUser';
import toast from 'react-hot-toast';

interface BookingModalProps {
  isOpen: boolean;
  onClose: () => void;
  flight: Flight | null;
  selectedClass: SeatClass | null;
  onSuccess: () => void;
}

interface PassengerFormData {
  passenger_name: string;
  passenger_dob: string;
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
  const [passengers, setPassengers] = useState<PassengerFormData[]>([
    { passenger_name: '', passenger_dob: '' }
  ]);

  if (!flight || !selectedClass) return null;

  /** Calculate age and passenger type from date of birth. */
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

  /** Update a passenger field in state. */
  const updatePassenger = (index: number, field: keyof PassengerFormData, value: string) => {
    setPassengers((currentPassengers) =>
      currentPassengers.map((passenger, passengerIndex) =>
        passengerIndex === index ? { ...passenger, [field]: value } : passenger
      )
    );
  };

  /** Add a new passenger row. */
  const addPassenger = () => {
    if (passengers.length >= 10) {
      toast.error('Maximum 10 passengers allowed per booking');
      return;
    }
    setPassengers((currentPassengers) => [
      ...currentPassengers,
      { passenger_name: '', passenger_dob: '' }
    ]);
  };

  /** Remove a passenger row. */
  const removePassenger = (index: number) => {
    if (passengers.length === 1) {
      toast.error('At least one passenger is required');
      return;
    }
    setPassengers((currentPassengers) => currentPassengers.filter((_, passengerIndex) => passengerIndex !== index));
  };

  /** Reset modal passenger state. */
  const resetPassengers = () => {
    setPassengers([{ passenger_name: '', passenger_dob: '' }]);
  };

  const passengerSummaries = passengers.map((passenger) => {
    const info = calculateAgeAndType(passenger.passenger_dob);
    if (!info) {
      return {
        info: null,
        fare: {
          base: selectedClass.price,
          discount: 0,
          discountPct: 0,
          final: selectedClass.price,
          seatRequired: true
        }
      };
    }

    const category = AGE_CATEGORIES[info.type];
    const discountAmount = Math.floor(selectedClass.price * (category.discount / 100));
    return {
      info,
      fare: {
        base: selectedClass.price,
        discount: discountAmount,
        discountPct: category.discount,
        final: selectedClass.price - discountAmount,
        seatRequired: category.seatRequired
      }
    };
  });

  const adultCount = passengerSummaries.filter((summary) => summary.info?.type === 'adult').length;
  const infantCount = passengerSummaries.filter((summary) => summary.info?.type === 'infant').length;
  const validationMessage =
    infantCount === 0
      ? null
      : adultCount === 0
        ? 'Infants require at least one adult passenger in the same booking.'
        : infantCount > adultCount
          ? `Cannot book ${infantCount} infants with only ${adultCount} adult(s). Maximum 1 infant per adult.`
          : `${adultCount} adult(s), ${infantCount} infant(s) - Valid booking`;

  const totalFare = passengerSummaries.reduce((sum, summary) => sum + summary.fare.final, 0);
  const totalSeatsConsumed = passengerSummaries.reduce(
    (sum, summary) => sum + (summary.fare.seatRequired ? 1 : 0),
    0
  );

  /** Submit booking for one or more passengers. */
  const handleConfirmBooking = async () => {
    if (!user) {
      toast.error('Please sign in to book a flight');
      return;
    }

    for (const passenger of passengers) {
      if (!passenger.passenger_name.trim()) {
        toast.error('Please enter all passenger names');
        return;
      }
      if (!passenger.passenger_dob) {
        toast.error('Please enter all passenger dates of birth');
        return;
      }
      const birthDate = new Date(passenger.passenger_dob);
      if (birthDate > new Date()) {
        toast.error('Date of birth cannot be in the future');
        return;
      }
      if (!calculateAgeAndType(passenger.passenger_dob)) {
        toast.error('Invalid passenger date of birth');
        return;
      }
    }

    if (infantCount > 0 && adultCount === 0) {
      toast.error('Infants require at least one adult passenger in the same booking');
      return;
    }

    if (infantCount > adultCount) {
      toast.error(`Cannot book ${infantCount} infants with only ${adultCount} adult(s)`);
      return;
    }

    setIsLoading(true);
    try {
      const result = passengers.length === 1
        ? await bookFlight({
            user_id: user.user_id,
            name: user.name,
            flight_id: flight.flight_id,
            seat_class_id: selectedClass.seat_class_id,
            passenger_name: passengers[0].passenger_name,
            passenger_dob: passengers[0].passenger_dob,
          })
        : await bookFlightMultiPassenger({
            user_id: user.user_id,
            name: user.name,
            flight_id: flight.flight_id,
            seat_class_id: selectedClass.seat_class_id,
            passengers,
          });

      if (isErrorResponse(result)) {
        toast.error(result.details || result.error);
        return;
      }

      toast.success('Flight booked successfully!');
      onSuccess();
      onClose();
      resetPassengers();
    } catch (error) {
      const err = error as ErrorResponse;
      toast.error(err.details || err.error || 'Failed to book flight');
    } finally {
      setIsLoading(false);
    }
  };

  const benefits = CLASS_BENEFITS[selectedClass.class_type] || [];

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Confirm Your Booking" size="md">
      <div className="space-y-6">
        <div className="p-4 rounded" style={{ backgroundColor: 'var(--cds-layer-02)', border: `1px solid var(--cds-border-subtle-01)` }}>
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded" style={{ backgroundColor: 'var(--cds-button-primary)' }}>
              <Plane size={24} style={{ color: 'white' }} />
            </div>
            <div>
              <h3 className="text-xl font-bold" style={{ color: 'var(--cds-text-primary)' }}>{flight.origin} → {flight.destination}</h3>
              <p className="text-sm" style={{ color: 'var(--cds-text-secondary)' }}>Flight #{flight.flight_id}</p>
            </div>
          </div>
          <div className="space-y-3">
            <div className="flex items-start gap-3">
              <Calendar size={20} style={{ color: 'var(--cds-button-primary)', marginTop: '2px' }} />
              <div>
                <p className="text-xs" style={{ color: 'var(--cds-text-secondary)' }}>Departure</p>
                <p className="font-medium" style={{ color: 'var(--cds-text-primary)' }}>{formatDate(flight.departure_time)}</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <Calendar size={20} style={{ color: 'var(--cds-button-primary)', marginTop: '2px' }} />
              <div>
                <p className="text-xs" style={{ color: 'var(--cds-text-secondary)' }}>Arrival</p>
                <p className="font-medium" style={{ color: 'var(--cds-text-primary)' }}>{formatDate(flight.arrival_time)}</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <Time size={20} style={{ color: 'var(--cds-button-primary)', marginTop: '2px' }} />
              <div>
                <p className="text-xs" style={{ color: 'var(--cds-text-secondary)' }}>Duration</p>
                <p className="font-medium" style={{ color: 'var(--cds-text-primary)' }}>{calculateDuration(flight.departure_time, flight.arrival_time)}</p>
              </div>
            </div>
          </div>
        </div>

        <div className="p-4 rounded" style={{ backgroundColor: 'var(--cds-layer-02)', border: `1px solid var(--cds-border-subtle-01)` }}>
          <h4 className="text-sm font-semibold mb-3" style={{ color: 'var(--cds-text-primary)' }}>Selected Class</h4>
          <div className="mb-3">
            <span className="text-2xl font-bold uppercase tracking-wide" style={{ color: 'var(--cds-text-primary)' }}>
              {selectedClass.class_type === 'economy' && '💺'}
              {selectedClass.class_type === 'business' && '💼'}
              {selectedClass.class_type === 'galaxium' && '⭐'}
              {' '}{selectedClass.class_type}
            </span>
          </div>
          {benefits.length > 0 && (
            <div>
              <p className="text-xs mb-2" style={{ color: 'var(--cds-text-secondary)' }}>Your experience includes:</p>
              <ul className="space-y-1">
                {benefits.map((benefit, i) => (
                  <li key={i} className="text-sm" style={{ color: 'var(--cds-text-secondary)' }}>✓ {benefit}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {user && (
          <div className="p-4 rounded" style={{ backgroundColor: 'var(--cds-layer-02)', border: `1px solid var(--cds-border-subtle-01)` }}>
            <h4 className="text-sm font-semibold mb-2" style={{ color: 'var(--cds-text-primary)' }}>Booking Made By</h4>
            <p style={{ color: 'var(--cds-text-primary)' }}>{user.name}</p>
            <p className="text-sm" style={{ color: 'var(--cds-text-secondary)' }}>{user.email}</p>
          </div>
        )}

        <div className="p-4 rounded" style={{ backgroundColor: 'var(--cds-layer-02)', border: `1px solid var(--cds-border-subtle-01)` }}>
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <UserMultiple size={20} style={{ color: 'var(--cds-button-primary)' }} />
              <h4 className="text-sm font-semibold" style={{ color: 'var(--cds-text-primary)' }}>Passenger Details</h4>
            </div>
            <Button size="sm" onClick={addPassenger}>Add Passenger</Button>
          </div>

          <div className="space-y-4">
            {passengers.map((passenger, index) => {
              const summary = passengerSummaries[index];
              const passengerType = summary.info?.type;
              const passengerAge = summary.info?.age;

              return (
                <div
                  key={index}
                  className="p-3 rounded space-y-3"
                  style={{ backgroundColor: 'var(--cds-layer-01)', border: `1px solid var(--cds-border-subtle-01)` }}
                >
                  <div className="flex items-center justify-between">
                    <h5 className="text-sm font-semibold" style={{ color: 'var(--cds-text-primary)' }}>
                      Passenger {index + 1}
                    </h5>
                    {passengers.length > 1 && (
                      <Button size="sm" variant="danger" onClick={() => removePassenger(index)}>
                        Remove
                      </Button>
                    )}
                  </div>

                  <Input
                    label="Passenger Name"
                    value={passenger.passenger_name}
                    onChange={(e) => updatePassenger(index, 'passenger_name', e.target.value)}
                    placeholder="Enter full name as per ID"
                    required
                  />

                  <Input
                    label="Date of Birth"
                    type="date"
                    value={passenger.passenger_dob}
                    onChange={(e) => updatePassenger(index, 'passenger_dob', e.target.value)}
                    max={new Date().toISOString().split('T')[0]}
                    required
                  />

                  {passengerType && (
                    <div className="p-3 rounded" style={{ backgroundColor: 'var(--cds-layer-02)', border: `1px solid var(--cds-border-subtle-01)` }}>
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-2xl">{AGE_CATEGORIES[passengerType].icon}</span>
                        <div>
                          <p className="text-sm font-semibold" style={{ color: 'var(--cds-text-primary)' }}>{AGE_CATEGORIES[passengerType].label}</p>
                          <p className="text-xs" style={{ color: 'var(--cds-text-secondary)' }}>Age: {passengerAge} years</p>
                        </div>
                      </div>
                      {AGE_CATEGORIES[passengerType].discount > 0 && (
                        <div className="mt-2 px-2 py-1 rounded" style={{ backgroundColor: 'var(--cds-support-success)', opacity: 0.2, border: `1px solid var(--cds-support-success)` }}>
                          <p className="text-xs font-medium" style={{ color: 'var(--cds-support-success)' }}>✓ {AGE_CATEGORIES[passengerType].discount}% Discount Applied</p>
                        </div>
                      )}
                      <div className="mt-2 flex items-center gap-2 text-xs" style={{ color: 'var(--cds-text-secondary)' }}>
                        {AGE_CATEGORIES[passengerType].seatRequired ? (
                          <><span className="w-2 h-2 rounded-full" style={{ backgroundColor: 'var(--cds-support-success)' }}></span>Seat Required</>
                        ) : (
                          <><span className="w-2 h-2 rounded-full" style={{ backgroundColor: 'var(--cds-support-warning)' }}></span>No Seat Required (Travels on Adult's Lap)</>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {validationMessage && (
            <div
              className="mt-4 p-3 rounded text-sm"
              style={{
                backgroundColor: infantCount > 0 && infantCount <= adultCount ? 'rgba(36, 161, 72, 0.12)' : 'rgba(218, 30, 40, 0.12)',
                color: infantCount > 0 && infantCount <= adultCount ? 'var(--cds-support-success)' : 'var(--cds-support-error)',
                border: `1px solid ${infantCount > 0 && infantCount <= adultCount ? 'var(--cds-support-success)' : 'var(--cds-support-error)'}`
              }}
            >
              {validationMessage}
            </div>
          )}
        </div>

        <div className="p-4 rounded" style={{ backgroundColor: 'var(--cds-button-primary)' }}>
          <h4 className="font-semibold mb-3" style={{ color: 'white' }}>Fare Breakdown</h4>
          <div className="space-y-2">
            {passengerSummaries.map((summary, index) => (
              <div key={index} className="flex items-center justify-between text-sm" style={{ color: 'rgba(255,255,255,0.9)' }}>
                <span>Passenger {index + 1}</span>
                <span>{formatCurrency(summary.fare.final)}</span>
              </div>
            ))}
            <div className="flex items-center justify-between">
              <span style={{ color: 'rgba(255,255,255,0.8)' }}>Seats Consumed</span>
              <span className="font-medium" style={{ color: 'white' }}>{totalSeatsConsumed}</span>
            </div>
            <div className="pt-2 flex items-center justify-between" style={{ borderTop: '1px solid rgba(255,255,255,0.2)' }}>
              <div className="flex items-center gap-2">
                <Currency size={24} style={{ color: 'white' }} />
                <span className="font-semibold" style={{ color: 'white' }}>Total Price</span>
              </div>
              <span className="text-2xl font-bold" style={{ color: 'white' }}>{formatCurrency(totalFare)}</span>
            </div>
          </div>
        </div>

        <div className="flex gap-3">
          <Button variant="secondary" onClick={onClose} disabled={isLoading} className="flex-1">Cancel</Button>
          <Button onClick={handleConfirmBooking} isLoading={isLoading} className="flex-1">Confirm Booking</Button>
        </div>

        <p className="text-xs text-center" style={{ color: 'var(--cds-text-secondary)' }}>By confirming, you agree to our terms and conditions</p>
      </div>
    </Modal>
  );
};

// Made with Bob
