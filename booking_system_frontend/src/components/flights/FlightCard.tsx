import type { Flight, SeatClass } from '../../types';
import { Card, Button } from '../common';
import { Plane, Time } from '@carbon/icons-react';
import { formatCurrency, formatDate, formatTime, calculateDuration } from '../../utils/formatters';

interface FlightCardProps {
  flight: Flight;
  onBook: (flight: Flight, seatClass: SeatClass) => void;
}

const CLASS_CONFIG = {
  economy: {
    icon: '💺',
    color: 'var(--cds-support-info)',
    bgColor: 'var(--cds-layer-02)',
    benefits: []
  },
  business: {
    icon: '💼',
    color: 'var(--cds-support-warning)',
    bgColor: 'var(--cds-layer-02)',
    benefits: ['Priority boarding', 'Extra legroom', 'Premium meals']
  },
  galaxium: {
    icon: '⭐',
    color: 'var(--cds-button-primary)',
    bgColor: 'var(--cds-layer-02)',
    benefits: ['VIP lounge', 'Luxury suite', 'Gourmet meals', 'Personal concierge']
  }
};

export const FlightCard = ({ flight, onBook }: FlightCardProps) => {
  return (
    <Card className="h-full flex flex-col">
      {/* Route Header */}
      <div className="flex items-center justify-between mb-4 pb-4" style={{ borderBottom: `1px solid var(--cds-border-subtle-01)` }}>
        <div className="flex items-center gap-3">
          <div className="p-2 rounded" style={{ backgroundColor: 'var(--cds-button-primary)' }}>
            <Plane size={24} style={{ color: 'white' }} />
          </div>
          <div>
            <h3 className="text-xl font-bold" style={{ color: 'var(--cds-text-primary)' }}>
              {flight.origin} → {flight.destination}
            </h3>
            <p className="text-sm" style={{ color: 'var(--cds-text-secondary)' }}>
              Flight #{flight.flight_id}
            </p>
          </div>
        </div>
      </div>

      {/* Flight Details */}
      <div className="space-y-3 mb-6">
        {/* Departure & Arrival */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <p className="text-xs mb-1" style={{ color: 'var(--cds-text-secondary)' }}>Departure</p>
            <p className="text-sm font-medium" style={{ color: 'var(--cds-text-primary)' }}>
              {formatDate(flight.departure_time, 'MMM dd, yyyy')}
            </p>
            <p className="text-lg font-bold" style={{ color: 'var(--cds-button-primary)' }}>
              {formatTime(flight.departure_time)}
            </p>
          </div>
          <div>
            <p className="text-xs mb-1" style={{ color: 'var(--cds-text-secondary)' }}>Arrival</p>
            <p className="text-sm font-medium" style={{ color: 'var(--cds-text-primary)' }}>
              {formatDate(flight.arrival_time, 'MMM dd, yyyy')}
            </p>
            <p className="text-lg font-bold" style={{ color: 'var(--cds-button-primary)' }}>
              {formatTime(flight.arrival_time)}
            </p>
          </div>
        </div>

        {/* Duration */}
        <div className="flex items-center gap-2" style={{ color: 'var(--cds-text-secondary)' }}>
          <Time size={16} />
          <span className="text-sm">
            Duration: {calculateDuration(flight.departure_time, flight.arrival_time)}
          </span>
        </div>
      </div>

      {/* Seat Classes */}
      <div className="space-y-3 flex-1">
        {flight.seat_classes && flight.seat_classes.length > 0 ? (
          flight.seat_classes.map((seatClass) => {
            const config = CLASS_CONFIG[seatClass.class_type];
            const isSoldOut = seatClass.seats_available === 0;
            const isLowSeats = seatClass.seats_available <= 2 && !isSoldOut;

            return (
              <div
                key={seatClass.seat_class_id}
                className="border-2 rounded p-4 transition-all"
                style={{ 
                  borderColor: config.color,
                  backgroundColor: config.bgColor
                }}
              >
                {/* Class Header */}
                <div className="flex items-center justify-between mb-2">
                  <h4 className="text-lg font-bold uppercase tracking-wide" style={{ color: 'var(--cds-text-primary)' }}>
                    {config.icon} {seatClass.class_type}
                  </h4>
                  <span className="text-2xl font-bold" style={{ color: 'var(--cds-text-primary)' }}>
                    {formatCurrency(seatClass.price)}
                  </span>
                </div>

                {/* Availability */}
                <div 
                  className="text-sm mb-3" 
                  style={{ 
                    color: isLowSeats ? 'var(--cds-support-warning)' : 'var(--cds-text-secondary)',
                    fontWeight: isLowSeats ? 600 : 400
                  }}
                >
                  {isSoldOut ? '❌ Sold Out' : `✓ ${seatClass.seats_available} seats available`}
                </div>

                {/* Benefits */}
                {config.benefits.length > 0 && (
                  <ul className="text-xs mb-3 space-y-1" style={{ color: 'var(--cds-text-secondary)' }}>
                    {config.benefits.map((benefit, i) => (
                      <li key={i}>• {benefit}</li>
                    ))}
                  </ul>
                )}

                {/* Book Button */}
                <Button
                  onClick={() => onBook(flight, seatClass)}
                  disabled={isSoldOut}
                  variant={seatClass.class_type === 'galaxium' ? 'primary' : 'secondary'}
                  className="w-full"
                  size="sm"
                >
                  {isSoldOut ? 'Sold Out' : `Book ${seatClass.class_type}`}
                </Button>
              </div>
            );
          })
        ) : (
          <div className="text-center py-4" style={{ color: 'var(--cds-text-secondary)' }}>
            No seat classes available
          </div>
        )}
      </div>
    </Card>
  );
};

// Made with Bob
