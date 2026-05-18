import type { Booking, Flight } from '../../types';
import { Card, Button } from '../common';
import { Plane, Calendar, CheckmarkFilled, CloseFilled, Time, User, Tag } from '@carbon/icons-react';
import { formatDate, formatCurrency } from '../../utils/formatters';

interface BookingCardProps {
  booking: Booking;
  flight?: Flight;
  onCancel: (bookingId: number) => void;
  isCancelling?: boolean;
}

const CLASS_BADGES = {
  economy: { icon: '💺', color: 'var(--cds-support-info)' },
  business: { icon: '💼', color: 'var(--cds-support-warning)' },
  galaxium: { icon: '⭐', color: 'var(--cds-button-primary)' }
};

const PASSENGER_TYPE_LABELS = {
  infant: { label: 'Infant', icon: '👶', color: 'var(--cds-support-error)' },
  child: { label: 'Child', icon: '🧒', color: 'var(--cds-support-info)' },
  kids: { label: 'Kids', icon: '👦', color: 'var(--cds-support-info)' },
  adult: { label: 'Adult', icon: '👤', color: 'var(--cds-support-success)' },
  senior: { label: 'Senior', icon: '👴', color: 'var(--cds-button-primary)' }
};

export const BookingCard = ({ booking, flight, onCancel, isCancelling }: BookingCardProps) => {
  const getStatusIcon = () => {
    switch (booking.status) {
      case 'confirmed':
        return <CheckmarkFilled size={20} style={{ color: 'var(--cds-support-success)' }} />;
      case 'cancelled':
        return <CloseFilled size={20} style={{ color: 'var(--cds-support-error)' }} />;
      case 'completed':
        return <CheckmarkFilled size={20} style={{ color: 'var(--cds-support-info)' }} />;
      default:
        return <Time size={20} style={{ color: 'var(--cds-text-secondary)' }} />;
    }
  };

  const getStatusColor = () => {
    switch (booking.status) {
      case 'confirmed':
        return 'var(--cds-support-success)';
      case 'cancelled':
        return 'var(--cds-support-error)';
      case 'completed':
        return 'var(--cds-support-info)';
      default:
        return 'var(--cds-text-secondary)';
    }
  };

  const canCancel = booking.status === 'confirmed';
  const passengerTypeInfo = PASSENGER_TYPE_LABELS[booking.passenger_type];
  const passengers = booking.passengers?.length > 0
    ? booking.passengers
    : [{
        passenger_id: booking.booking_id,
        booking_id: booking.booking_id,
        passenger_name: booking.passenger_name,
        passenger_type: booking.passenger_type,
        passenger_age: booking.passenger_age,
        passenger_dob: booking.passenger_dob,
        seat_required: booking.seat_required,
        base_fare: booking.base_fare,
        discount_percentage: booking.discount_percentage,
        discount_amount: booking.discount_amount,
        final_fare: booking.final_fare
      }];

  return (
    <Card>
      {/* Header */}
      <div className="flex items-start justify-between mb-4 pb-4" style={{ borderBottom: `1px solid var(--cds-border-subtle-01)` }}>
        <div className="flex items-center gap-3">
          <div className="p-2 rounded" style={{ backgroundColor: 'var(--cds-button-primary)' }}>
            <Plane size={20} style={{ color: 'white' }} />
          </div>
          <div>
            <p className="text-sm" style={{ color: 'var(--cds-text-secondary)' }}>Booking #{booking.booking_id}</p>
            <div className="flex items-center gap-2 mt-1">
              {getStatusIcon()}
              <span className="text-sm font-semibold capitalize" style={{ color: getStatusColor() }}>
                {booking.status}
              </span>
            </div>
          </div>
        </div>
        
        {/* Seat Class Badge */}
        {flight && flight.seat_classes && (
          (() => {
            const seatClass = flight.seat_classes.find(sc => sc.seat_class_id === booking.seat_class_id);
            if (seatClass) {
              const badge = CLASS_BADGES[seatClass.class_type];
              return (
                <span 
                  className="px-3 py-1 rounded-full text-xs font-bold uppercase text-white"
                  style={{ backgroundColor: badge.color }}
                >
                  {badge.icon} {seatClass.class_type}
                </span>
              );
            }
            return null;
          })()
        )}
      </div>

      {/* Flight Details */}
      {flight ? (
        <div className="space-y-3 mb-4">
          <div>
            <h3 className="text-xl font-bold mb-1" style={{ color: 'var(--cds-text-primary)' }}>
              {flight.origin} → {flight.destination}
            </h3>
            <p className="text-sm" style={{ color: 'var(--cds-text-secondary)' }}>Flight #{flight.flight_id}</p>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs mb-1" style={{ color: 'var(--cds-text-secondary)' }}>Departure</p>
              <p className="text-sm font-medium" style={{ color: 'var(--cds-text-primary)' }}>
                {formatDate(flight.departure_time)}
              </p>
            </div>
            <div>
              <p className="text-xs mb-1" style={{ color: 'var(--cds-text-secondary)' }}>Arrival</p>
              <p className="text-sm font-medium" style={{ color: 'var(--cds-text-primary)' }}>
                {formatDate(flight.arrival_time)}
              </p>
            </div>
          </div>

          {/* Passenger Information */}
          <div className="p-3 rounded" style={{
            backgroundColor: 'var(--cds-layer-02)',
            border: `1px solid var(--cds-border-subtle-01)`
          }}>
            <div className="flex items-center gap-2 mb-2">
              <User size={16} style={{ color: 'var(--cds-button-primary)' }} />
              <h4 className="text-sm font-semibold" style={{ color: 'var(--cds-text-primary)' }}>
                Passenger Details ({booking.total_passengers})
              </h4>
            </div>
            <div className="space-y-3">
              {passengers.map((passenger) => {
                const passengerInfo = PASSENGER_TYPE_LABELS[passenger.passenger_type];
                return (
                  <div key={passenger.passenger_id} className="pb-3 last:pb-0" style={{ borderBottom: `1px solid var(--cds-border-subtle-01)` }}>
                    <p className="text-sm font-medium" style={{ color: 'var(--cds-text-primary)' }}>{passenger.passenger_name}</p>
                    <div className="flex items-center gap-2">
                      <span className="text-lg">{passengerInfo.icon}</span>
                      <span className="text-xs font-medium" style={{ color: passengerInfo.color }}>
                        {passengerInfo.label} ({passenger.passenger_age} years)
                      </span>
                    </div>
                    <div className="flex items-center gap-2 text-xs mt-1" style={{ color: 'var(--cds-text-secondary)' }}>
                      {passenger.seat_required === 1 ? (
                        <>
                          <span className="w-2 h-2 rounded-full" style={{ backgroundColor: 'var(--cds-support-success)' }}></span>
                          Seat Allocated
                        </>
                      ) : (
                        <>
                          <span className="w-2 h-2 rounded-full" style={{ backgroundColor: 'var(--cds-support-warning)' }}></span>
                          No Seat Required
                        </>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Fare Breakdown */}
          <div className="p-3 rounded" style={{
            backgroundColor: 'var(--cds-layer-02)',
            border: `1px solid var(--cds-border-subtle-01)`
          }}>
            <div className="flex items-center gap-2 mb-2">
              <Tag size={16} style={{ color: 'var(--cds-button-primary)' }} />
              <h4 className="text-sm font-semibold" style={{ color: 'var(--cds-text-primary)' }}>Fare Breakdown</h4>
            </div>
            <div className="space-y-2">
              {passengers.map((passenger) => (
                <div key={passenger.passenger_id} className="text-sm">
                  <div className="flex justify-between">
                    <span style={{ color: 'var(--cds-text-secondary)' }}>{passenger.passenger_name}</span>
                    <span style={{ color: 'var(--cds-text-primary)' }}>{formatCurrency(passenger.final_fare)}</span>
                  </div>
                  {passenger.discount_percentage > 0 && (
                    <div className="flex justify-between text-xs" style={{ color: 'var(--cds-support-success)' }}>
                      <span>Discount ({passenger.discount_percentage}%)</span>
                      <span>- {formatCurrency(passenger.discount_amount)}</span>
                    </div>
                  )}
                </div>
              ))}
              <div className="flex justify-between text-sm">
                <span style={{ color: 'var(--cds-text-secondary)' }}>Seats Consumed</span>
                <span style={{ color: 'var(--cds-text-primary)' }}>{booking.seats_consumed}</span>
              </div>
              <div className="pt-2 flex justify-between" style={{ borderTop: `1px solid var(--cds-border-subtle-01)` }}>
                <span className="text-sm font-semibold" style={{ color: 'var(--cds-text-primary)' }}>Total Fare</span>
                <span className="text-lg font-bold" style={{ color: 'var(--cds-text-primary)' }}>
                  {formatCurrency(booking.total_fare)}
                </span>
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="mb-4">
          <p className="text-sm" style={{ color: 'var(--cds-text-secondary)' }}>Flight ID: {booking.flight_id}</p>
        </div>
      )}

      {/* Booking Time */}
      <div className="space-y-2 mb-4">
        <div className="flex items-center gap-2 text-sm" style={{ color: 'var(--cds-text-secondary)' }}>
          <Calendar size={16} />
          <span>Booked on {formatDate(booking.booking_time)}</span>
        </div>
        
        {/* Cancellation Time */}
        {booking.status === 'cancelled' && booking.cancellation_time && (
          <div className="flex items-center gap-2 text-sm" style={{ color: 'var(--cds-support-error)' }}>
            <CloseFilled size={16} />
            <span>Cancelled on {formatDate(booking.cancellation_time)}</span>
          </div>
        )}
      </div>

      {/* Cancel Button */}
      {canCancel && (
        <Button
          variant="danger"
          size="sm"
          onClick={() => onCancel(booking.booking_id)}
          isLoading={isCancelling}
          className="w-full"
        >
          Cancel Booking
        </Button>
      )}
    </Card>
  );
};

// Made with Bob
