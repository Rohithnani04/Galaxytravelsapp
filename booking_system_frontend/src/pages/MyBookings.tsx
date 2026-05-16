import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import type { Booking, Flight, ErrorResponse } from '../types';
import { LoadingSpinner, Modal, Button } from '../components/common';
import { BookingCard } from '../components/bookings/BookingCard';
import { getUserBookings, getFlights, cancelBooking, isErrorResponse } from '../services/api';
import { useUser } from '../hooks/useUser';
import { WarningAlt } from '@carbon/icons-react';
import toast from 'react-hot-toast';

export const MyBookings = () => {
  const { user } = useUser();
  const navigate = useNavigate();
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [flights, setFlights] = useState<Flight[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [cancellingId, setCancellingId] = useState<number | null>(null);
  const [showCancelModal, setShowCancelModal] = useState(false);
  const [bookingToCancel, setBookingToCancel] = useState<number | null>(null);

  useEffect(() => {
    if (!user) {
      navigate('/flights');
      return;
    }
    loadData();
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user, navigate]);

  const loadData = async () => {
    if (!user) return;

    setIsLoading(true);
    try {
      const [bookingsData, flightsData] = await Promise.all([
        getUserBookings(user.user_id),
        getFlights(),
      ]);
      
      // Handle error responses
      if (isErrorResponse(bookingsData)) {
        toast.error(bookingsData.details || bookingsData.error);
        setBookings([]);
      } else {
        setBookings(Array.isArray(bookingsData) ? bookingsData : []);
      }
      
      if (isErrorResponse(flightsData)) {
        toast.error('Failed to load flights');
        setFlights([]);
      } else {
        setFlights(Array.isArray(flightsData) ? flightsData : []);
      }
    } catch (error: unknown) {
      toast.error('Failed to load bookings');
      console.error(error);
      setBookings([]);
      setFlights([]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCancelClick = (bookingId: number) => {
    setBookingToCancel(bookingId);
    setShowCancelModal(true);
  };

  const handleConfirmCancel = async () => {
    if (!bookingToCancel) return;

    setCancellingId(bookingToCancel);
    setShowCancelModal(false);

    try {
      const result = await cancelBooking(bookingToCancel);

      if (isErrorResponse(result)) {
        toast.error(result.details || result.error);
        return;
      }

      toast.success('Booking cancelled successfully');
      loadData(); // Reload bookings
    } catch (error: unknown) {
      const err = error as ErrorResponse;
      toast.error(err.details || err.error || 'Failed to cancel booking');
    } finally {
      setCancellingId(null);
      setBookingToCancel(null);
    }
  };

  const getFlightForBooking = (booking: Booking): Flight | undefined => {
    return flights.find((f) => f.flight_id === booking.flight_id);
  };

  const activeBookings = bookings.filter((b) => b.status === 'confirmed');
  const cancelledBookings = bookings.filter((b) => b.status === 'cancelled');
  const completedBookings = bookings.filter((b) => b.status === 'completed');

  if (!user) {
    return null;
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-4xl md:text-5xl font-bold mb-4" style={{ color: 'var(--cds-text-primary)' }}>
          My <span style={{ color: 'var(--cds-button-primary)' }}>Bookings</span>
        </h1>
        <p className="text-lg" style={{ color: 'var(--cds-text-secondary)' }}>
          Manage your travel reservations
        </p>
      </div>

      {isLoading ? (
        <LoadingSpinner size="lg" text="Loading your bookings..." />
      ) : bookings.length === 0 ? (
        <div 
          className="p-12 text-center rounded"
          style={{ 
            backgroundColor: 'var(--cds-layer-01)',
            border: `1px solid var(--cds-border-subtle-01)`
          }}
        >
          <WarningAlt size={48} style={{ color: 'var(--cds-text-secondary)', margin: '0 auto 1rem' }} />
          <h3 className="text-xl font-semibold mb-2" style={{ color: 'var(--cds-text-primary)' }}>
            No bookings yet
          </h3>
          <p className="mb-6" style={{ color: 'var(--cds-text-secondary)' }}>
            Start your adventure by booking your first flight!
          </p>
          <Button onClick={() => navigate('/flights')}>
            Browse Flights
          </Button>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Active Bookings */}
          {activeBookings.length > 0 && (
            <div>
              <h2 className="text-2xl font-bold mb-4" style={{ color: 'var(--cds-text-primary)' }}>
                Active Bookings ({activeBookings.length})
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {activeBookings.map((booking) => (
                  <BookingCard
                    key={booking.booking_id}
                    booking={booking}
                    flight={getFlightForBooking(booking)}
                    onCancel={handleCancelClick}
                    isCancelling={cancellingId === booking.booking_id}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Cancelled Bookings */}
          {cancelledBookings.length > 0 && (
            <div>
              <h2 className="text-2xl font-bold mb-4" style={{ color: 'var(--cds-text-primary)' }}>
                Cancelled Bookings ({cancelledBookings.length})
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {cancelledBookings.map((booking) => (
                  <BookingCard
                    key={booking.booking_id}
                    booking={booking}
                    flight={getFlightForBooking(booking)}
                    onCancel={handleCancelClick}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Completed Bookings */}
          {completedBookings.length > 0 && (
            <div>
              <h2 className="text-2xl font-bold mb-4" style={{ color: 'var(--cds-text-primary)' }}>
                Completed Bookings ({completedBookings.length})
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {completedBookings.map((booking) => (
                  <BookingCard
                    key={booking.booking_id}
                    booking={booking}
                    flight={getFlightForBooking(booking)}
                    onCancel={handleCancelClick}
                  />
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Cancel Confirmation Modal */}
      <Modal
        isOpen={showCancelModal}
        onClose={() => setShowCancelModal(false)}
        title="Cancel Booking"
        size="sm"
      >
        <div className="space-y-4">
          <p style={{ color: 'var(--cds-text-secondary)' }}>
            Are you sure you want to cancel this booking? This action cannot be undone.
          </p>
          <div className="flex gap-3">
            <Button
              variant="secondary"
              onClick={() => setShowCancelModal(false)}
              className="flex-1"
            >
              Keep Booking
            </Button>
            <Button
              variant="danger"
              onClick={handleConfirmCancel}
              className="flex-1"
            >
              Cancel Booking
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};

// Made with Bob
