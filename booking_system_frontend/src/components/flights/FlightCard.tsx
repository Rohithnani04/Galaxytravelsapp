import type { Flight, SeatClass } from '../../types';
import { Card, Button } from '../common';
import { Plane, Clock } from 'lucide-react';
import { formatCurrency, formatDate, formatTime, calculateDuration } from '../../utils/formatters';
import { motion } from 'framer-motion';

interface FlightCardProps {
  flight: Flight;
  onBook: (flight: Flight, seatClass: SeatClass) => void;
}

const CLASS_CONFIG = {
  economy: {
    icon: '💺',
    color: 'border-blue-500 bg-blue-500/10',
    hoverColor: 'hover:bg-blue-500/20',
    benefits: []
  },
  business: {
    icon: '💼',
    color: 'border-yellow-500 bg-yellow-500/10',
    hoverColor: 'hover:bg-yellow-500/20',
    benefits: ['Priority boarding', 'Extra legroom', 'Premium meals']
  },
  galaxium: {
    icon: '⭐',
    color: 'border-purple-500 bg-purple-500/10',
    hoverColor: 'hover:bg-purple-500/20',
    benefits: ['VIP lounge', 'Luxury suite', 'Gourmet meals', 'Personal concierge']
  }
};

export const FlightCard = ({ flight, onBook }: FlightCardProps) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -4 }}
      transition={{ duration: 0.3 }}
    >
      <Card className="h-full flex flex-col">
        {/* Route Header */}
        <div className="flex items-center justify-between mb-4 pb-4 border-b border-white/10">
          <div className="flex items-center gap-3">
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
        </div>

        {/* Flight Details */}
        <div className="space-y-3 mb-6">
          {/* Departure & Arrival */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs text-star-white/60 mb-1">Departure</p>
              <p className="text-sm font-medium text-star-white">
                {formatDate(flight.departure_time, 'MMM dd, yyyy')}
              </p>
              <p className="text-lg font-bold text-cosmic-purple">
                {formatTime(flight.departure_time)}
              </p>
            </div>
            <div>
              <p className="text-xs text-star-white/60 mb-1">Arrival</p>
              <p className="text-sm font-medium text-star-white">
                {formatDate(flight.arrival_time, 'MMM dd, yyyy')}
              </p>
              <p className="text-lg font-bold text-cosmic-purple">
                {formatTime(flight.arrival_time)}
              </p>
            </div>
          </div>

          {/* Duration */}
          <div className="flex items-center gap-2 text-star-white/70">
            <Clock size={16} />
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
                  className={`border-2 rounded-lg p-4 transition-all ${config.color} ${config.hoverColor}`}
                >
                  {/* Class Header */}
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="text-lg font-bold uppercase tracking-wide text-star-white">
                      {config.icon} {seatClass.class_type}
                    </h4>
                    <span className="text-2xl font-bold text-star-white">
                      {formatCurrency(seatClass.price)}
                    </span>
                  </div>

                  {/* Availability */}
                  <div className={`text-sm mb-3 ${isLowSeats ? 'text-solar-orange font-semibold' : 'text-star-white/70'}`}>
                    {isSoldOut ? '❌ Sold Out' : `✓ ${seatClass.seats_available} seats available`}
                  </div>

                  {/* Benefits */}
                  {config.benefits.length > 0 && (
                    <ul className="text-xs text-star-white/60 mb-3 space-y-1">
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
            <div className="text-center text-star-white/60 py-4">
              No seat classes available
            </div>
          )}
        </div>
      </Card>
    </motion.div>
  );
};

// Made with Bob
