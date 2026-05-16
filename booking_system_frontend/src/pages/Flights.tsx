import { useState, useEffect } from 'react';
import type { Flight, SeatClass } from '../types';
import { LoadingSpinner } from '../components/common';
import { FlightCard } from '../components/flights/FlightCard';
import { UserIdentification } from '../components/user/UserIdentification';
import { BookingModal } from '../components/bookings/BookingModal';
import { getFlights } from '../services/api';
import { useUser } from '../hooks/useUser';
import { Search, Filter } from '@carbon/icons-react';
import toast from 'react-hot-toast';

export const Flights = () => {
  const { user } = useUser();
  const [flights, setFlights] = useState<Flight[]>([]);
  const [filteredFlights, setFilteredFlights] = useState<Flight[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedFlight, setSelectedFlight] = useState<Flight | null>(null);
  const [selectedSeatClass, setSelectedSeatClass] = useState<SeatClass | null>(null);
  const [showUserModal, setShowUserModal] = useState(false);
  const [showBookingModal, setShowBookingModal] = useState(false);

  // Fetch flights on mount
  useEffect(() => {
    loadFlights();
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Filter flights when search term changes
  useEffect(() => {
    if (!searchTerm.trim()) {
      setFilteredFlights(flights);
      return;
    }

    const term = searchTerm.toLowerCase();
    const filtered = flights.filter(
      (flight) =>
        flight.origin.toLowerCase().includes(term) ||
        flight.destination.toLowerCase().includes(term)
    );
    setFilteredFlights(filtered);
  }, [searchTerm, flights]);

  const loadFlights = async (retryCount = 0) => {
    const MAX_RETRIES = 3;
    const RETRY_DELAY = 1000; // 1 second

    setIsLoading(true);
    try {
      const data = await getFlights();
      setFlights(data);
      setFilteredFlights(data);
    } catch (error: unknown) {
      if (retryCount < MAX_RETRIES) {
        // Retry after delay
        toast.error(`Failed to load flights. Retrying... (${retryCount + 1}/${MAX_RETRIES})`);
        await new Promise(resolve => setTimeout(resolve, RETRY_DELAY * (retryCount + 1)));
        return loadFlights(retryCount + 1);
      } else {
        // Max retries reached
        toast.error('Failed to load flights after multiple attempts');
        console.error('Failed to load flights:', error);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleBookFlight = (flight: Flight, seatClass: SeatClass) => {
    setSelectedFlight(flight);
    setSelectedSeatClass(seatClass);
    
    if (!user) {
      // Show user identification modal first
      setShowUserModal(true);
    } else {
      // Show booking confirmation modal
      setShowBookingModal(true);
    }
  };

  const handleUserIdentified = () => {
    // After user signs in, show booking modal
    setShowBookingModal(true);
  };

  const handleBookingSuccess = () => {
    // Reload flights to get updated seat availability
    loadFlights();
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-4xl md:text-5xl font-bold mb-4" style={{ color: 'var(--cds-text-primary)' }}>
          Available <span style={{ color: 'var(--cds-button-primary)' }}>Flights</span>
        </h1>
        <p className="text-lg" style={{ color: 'var(--cds-text-secondary)' }}>
          Choose your destination and embark on an adventure
        </p>
      </div>

      {/* Search and Filters */}
      <div 
        className="p-6 rounded"
        style={{ 
          backgroundColor: 'var(--cds-layer-01)',
          border: `1px solid var(--cds-border-subtle-01)`
        }}
      >
        <div className="flex flex-col md:flex-row gap-4">
          {/* Search */}
          <div className="flex-1 relative">
            <Search 
              className="absolute left-3 top-1/2 -translate-y-1/2" 
              size={20}
              style={{ color: 'var(--cds-text-secondary)' }}
            />
            <input
              type="text"
              placeholder="Search by origin or destination..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-3 rounded"
              style={{
                backgroundColor: 'var(--cds-field-01)',
                border: `1px solid var(--cds-border-subtle-01)`,
                color: 'var(--cds-text-primary)'
              }}
            />
          </div>

          {/* Filter indicator */}
          <div className="flex items-center gap-2" style={{ color: 'var(--cds-text-secondary)' }}>
            <Filter size={20} />
            <span className="text-sm">
              {filteredFlights.length} of {flights.length} flights
            </span>
          </div>
        </div>
      </div>

      {/* Flights Grid */}
      {isLoading ? (
        <LoadingSpinner size="lg" text="Loading flights..." />
      ) : filteredFlights.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-lg" style={{ color: 'var(--cds-text-secondary)' }}>
            {searchTerm ? 'No flights found matching your search' : 'No flights available'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredFlights.map((flight) => (
            <FlightCard
              key={flight.flight_id}
              flight={flight}
              onBook={handleBookFlight}
            />
          ))}
        </div>
      )}

      {/* User Identification Modal */}
      <UserIdentification
        isOpen={showUserModal}
        onClose={() => setShowUserModal(false)}
        onSuccess={handleUserIdentified}
      />

      {/* Booking Confirmation Modal */}
      <BookingModal
        isOpen={showBookingModal}
        onClose={() => setShowBookingModal(false)}
        flight={selectedFlight}
        selectedClass={selectedSeatClass}
        onSuccess={handleBookingSuccess}
      />
    </div>
  );
};

// Made with Bob
