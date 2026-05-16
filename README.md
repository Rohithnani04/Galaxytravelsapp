# 🚀 Galaxium Travels - Interplanetary Booking System

A complete full-stack application for booking interplanetary space travel, featuring a modern React frontend and a FastAPI backend with dual REST and MCP protocol support.

## 🌟 Features

- **Three-Tier Seat Classes** - Economy, Business, and Galaxium luxury classes with differentiated pricing
- **Infant Booking Support** - Book flights with infants (0-2 years) at 10% adult fare, no seat required
- **Modern Space-Themed UI** - Beautiful, responsive interface with animated starfield
- **Full Booking System** - Browse flights, select seat classes, make bookings, manage reservations
- **Dual Protocol Backend** - REST API and MCP (Model Context Protocol) support
- **Type-Safe** - Full TypeScript frontend and Python type hints
- **Real-Time Updates** - Live flight and seat availability per class
- **User Management** - Simple name/email authentication
- **Production Ready** - Optimized builds and comprehensive error handling

## 🏗️ Architecture

```
galaxium-travels/
├── booking_system_backend/     # FastAPI backend (Python)
│   ├── server.py              # Main server with REST & MCP
│   ├── services/              # Business logic layer
│   ├── models.py              # SQLAlchemy ORM models (with SeatClass)
│   ├── schemas.py             # Pydantic schemas
│   ├── seed.py                # Database seeding with seat classes
│   └── tests/                 # Comprehensive test suite
│
├── booking_system_frontend/    # React frontend (TypeScript)
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   │   ├── flights/       # Flight cards with seat class display
│   │   │   ├── bookings/      # Booking modals and cards
│   │   │   ├── common/        # Shared components (Button, Card, Modal, etc.)
│   │   │   ├── layout/        # Layout components (Header, Footer, Layout)
│   │   │   └── user/          # User identification components
│   │   ├── pages/            # Route pages (Home, Flights, MyBookings)
│   │   ├── services/         # API integration
│   │   ├── types/            # TypeScript definitions
│   │   ├── hooks/            # Custom React hooks (useUser)
│   │   └── utils/            # Utility functions (formatters)
│   └── dist/                 # Production build
│
├── plans/                     # Implementation documentation
│   ├── 01-seat-classes-implementation-plan.md
│   ├── 02-database-migration-strategy.md
│   └── 03-ui-ux-design-specifications.md
│
├── .bob/                      # Bob AI agent configuration
│   └── rules/                 # Agent rules and guidelines
├── start.sh                   # Unix/Mac startup script
└── AGENTS.md                  # Agent guidance documentation
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **npm** (comes with Node.js)

### Option 1: One-Command Start (Recommended)

#### On macOS/Linux:
```bash
./start.sh
```

#### On Windows:
```powershell
.\start.sh
```
(Note: Windows users can run the shell script using Git Bash or WSL)

This will automatically:
- ✅ Install all dependencies
- ✅ Start the backend server on port 8080
- ✅ Start the frontend dev server on port 5173
- ✅ Open both in separate terminal windows

### Option 2: Manual Start

#### Start Backend:
```bash
cd booking_system_backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

#### Start Frontend (in a new terminal):
```bash
cd booking_system_frontend
npm install
npm run dev
```

## 🌐 Access the Application

Once started, access:

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8080
- **API Documentation**: http://localhost:8080/docs
- **MCP Endpoint**: http://localhost:8080/mcp

## 📚 Documentation

### Backend
See [booking_system_backend/README.md](booking_system_backend/README.md) for:
- API endpoints documentation
- MCP tools reference
- Database schema
- Testing instructions

### Frontend
See [booking_system_frontend/README.md](booking_system_frontend/README.md) for:
- Component documentation
- Styling guide
- Build instructions
- Deployment options

## 🎯 User Guide

### Seat Classes

Galaxium Travels offers three distinct travel experiences:

#### 💺 Economy Class
- **Price**: Base fare
- **Capacity**: 50% of total seats
- **Features**: Standard seating, in-flight entertainment, complimentary snacks

#### 💼 Business Class
- **Price**: 1.5× Economy fare
- **Capacity**: 35% of total seats
- **Features**: Priority boarding, extra legroom, premium meals, lounge access, priority baggage

#### ⭐ Galaxium Class
- **Price**: 3× Economy fare
- **Capacity**: 15% of total seats
- **Features**: VIP lounge, luxury suite with panoramic views, gourmet meals, personal concierge, exclusive amenities

### Booking a Flight

1. **Browse Flights** - Navigate to the Flights page to see all available routes
2. **Compare Classes** - Each flight displays all three seat classes with pricing and availability
3. **Select Your Class** - Choose Economy, Business, or Galaxium based on your preferences
4. **Sign In/Register** - Enter your name and email when prompted
5. **Add Infant (Optional)** - Check "Traveling with Infant?" to add an infant passenger
   - Enter infant's full name
   - Provide date of birth (must be under 2 years old)
   - Infant fare is automatically calculated at 10% of adult fare
   - Infants travel on adult's lap and don't require a separate seat
6. **Review & Confirm** - Check flight details, selected class benefits, infant info (if applicable), and total price
7. **Manage Bookings** - View and cancel bookings from "My Bookings" page

### Infant Booking Rules

- **Age Limit**: Infants must be under 2 years old at time of booking
- **Ratio**: Maximum 1 infant per adult passenger
- **Pricing**: Infant fare is 10% of the selected seat class price
- **Seating**: Infants travel on adult's lap and do not consume a seat
- **Required Info**: Infant's full name and date of birth must be provided

### Demo Data

The system comes pre-seeded with:
- **10 Users** - Alice, Bob, Charlie, Diana, Eve, Frank, Grace, Heidi, Ivan, Judy
- **10 Flights** - Routes between Earth, Mars, Moon, Venus, Jupiter, Europa, Pluto
- **30 Seat Classes** - 3 classes per flight (Economy, Business, Galaxium)
- **20 Sample Bookings** - Various booking statuses across different seat classes, including some with infants

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database operations
- **Pydantic** - Data validation
- **FastMCP** - MCP protocol support
- **SQLite** - Lightweight database
- **Uvicorn** - ASGI server

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first styling
- **Framer Motion** - Smooth animations
- **React Router v6** - Client-side routing
- **Axios** - HTTP client
- **React Hot Toast** - Toast notifications
- **Lucide React** - Icon library
- **date-fns** - Date formatting

## 🧪 Testing

### Backend Tests
```bash
cd booking_system_backend
pytest
```

### Frontend Build Test
```bash
cd booking_system_frontend
npm run build
```

## 📦 Production Deployment

### Backend
```bash
cd booking_system_backend
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8080
```

### Frontend
```bash
cd booking_system_frontend
npm run build
# Deploy the 'dist' folder to your hosting service
```

### Docker Support
Both backend and frontend include Dockerfiles for containerized deployment.

## 🎨 Customization

### Change API URL
Edit `booking_system_frontend/.env`:
```env
VITE_API_URL=https://your-api-url.com
```

### Modify Theme Colors
Edit `booking_system_frontend/tailwind.config.js`:
```js
theme: {
  extend: {
    colors: {
      'space-dark': '#030712',
      'cosmic-purple': '#6366F1',
      'nebula-pink': '#EC4899',
      'economy-blue': '#3B82F6',
      'business-gold': '#F59E0B',
      'galaxium-purple': '#A855F7',
      // Add your colors
    }
  }
}
```

### Adjust Seat Class Distribution
Edit `booking_system_backend/seed.py` to modify the seat allocation percentages:
```python
economy_seats = int(total_seats * 0.50)    # 50% Economy
business_seats = int(total_seats * 0.35)   # 35% Business
galaxium_seats = total_seats - economy_seats - business_seats  # 15% Galaxium
```

### Customize Pricing Multipliers
Edit the pricing logic in `booking_system_backend/seed.py`:
```python
economy_price = base_price
business_price = int(economy_price * 1.5)  # 1.5× multiplier
galaxium_price = int(economy_price * 3)    # 3× multiplier
```

## 🐛 Troubleshooting

### Backend won't start
- Ensure Python 3.8+ is installed: `python --version`
- Check if port 8080 is available
- Verify all dependencies are installed: `pip install -r requirements.txt`

### Frontend won't start
- Ensure Node.js 18+ is installed: `node --version`
- Check if port 5173 is available
- Delete `node_modules` and reinstall: `rm -rf node_modules && npm install`

### Connection Issues
- Verify backend is running on http://localhost:8080
- Check CORS settings in backend
- Ensure `.env` file exists in frontend with correct API URL

## 📋 Implementation Details

### Seat Class System
The three-tier seat class system is implemented with:
- **Database**: Separate `seat_classes` table with foreign key to flights
- **Backend**: Service layer handles class-specific availability and pricing
- **Frontend**: Dynamic UI components display all classes with real-time availability
- **Migration**: Backward-compatible schema changes preserve existing data

### Infant Booking System
The infant booking feature includes:
- **Database**: Infant fields in `bookings` table (infant_count, infant_name, infant_date_of_birth, infant_fare)
- **Backend**: Age validation (0-2 years), 1:1 adult-infant ratio enforcement, automatic 10% fare calculation
- **Frontend**: Optional infant form in booking modal with date picker and validation
- **Testing**: Comprehensive test suite covering all validation scenarios

For detailed implementation information, see:
- [Seat Classes Implementation Plan](plans/01-seat-classes-implementation-plan.md)
- [Database Migration Strategy](plans/02-database-migration-strategy.md)
- [UI/UX Design Specifications](plans/03-ui-ux-design-specifications.md)
- [Infant Booking Feature Plan](plans/04-infant-booking-feature.md)

## 📄 License

This project is part of the Galaxium Travels booking system.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `pytest` (backend) and `npm run lint` (frontend)
5. Submit a pull request

## 📧 Support

For issues or questions:
- Check the documentation in each component's README
- Review `AGENTS.md` for project-specific patterns
- Review the planning documents in `plans/` directory
- Check the troubleshooting section above
- Open an issue on GitHub

---

**Built with ❤️ for space travelers** 🚀✨

*Explore the cosmos, one booking at a time!*

// Made with Bob