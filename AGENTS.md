# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Project Structure
Monorepo with separate backend (Python/FastAPI) and frontend (React/TypeScript) in `booking_system_backend/` and `booking_system_frontend/`.

## Critical Commands

### Backend (run from booking_system_backend/)
- `python server.py` - Start server (port 8080, auto-seeds DB)
- `pytest` - Run all tests
- `pytest tests/test_services.py::TestFlightService::test_list_flights_empty` - Run single test

### Frontend (run from booking_system_frontend/)
- `npm run dev` - Start dev server (port 5173)
- `npm run build` - Production build
- `npm run lint` - Run ESLint

## Non-Obvious Patterns

### Backend Architecture
- **MCP server MUST be created before FastAPI app** (server.py:14-16) - Required for proper lifespan combination
- **Service layer returns Union types** - Functions return `ModelOut | ErrorResponse`, not exceptions
- **Name validation in bookings** - `book_flight()` requires both user_id AND name match (services/booking.py:27-41)
- **Seats decrement on booking** - Flight.seats_available is modified directly in booking service (services/booking.py:44)
- **UTC timestamps as ISO strings** - booking_time stored as string, not datetime object (models.py:28)

### Frontend Patterns
- **API base URL from env** - Uses `import.meta.env.VITE_API_URL` (services/api.ts:13)
- **Error responses have specific structure** - Check `success: false` field, not HTTP status (services/api.ts:109-113)
- **User context in localStorage** - useUser hook persists to localStorage (hooks/useUser.tsx)
- **Backend endpoints lack /api prefix** - Direct paths like `/flights`, not `/api/flights` (services/api.ts:43)
- **Theme management** - useTheme hook manages Carbon theme (g10/g100) with localStorage persistence (hooks/useTheme.tsx)
- **Carbon Design System** - All components use Carbon React components, Carbon icons, and CSS custom properties (--cds-*)
- **No animations library** - framer-motion removed, using Carbon's built-in CSS transitions

### Testing
- **Tests use in-memory SQLite** - Fresh DB per test via conftest.py fixtures
- **Monkeypatch SessionLocal** - Tests patch both `db.SessionLocal` and `server.SessionLocal` (conftest.py:49-50)
- **Seed disabled in tests** - `server.seed` is monkeypatched to no-op (conftest.py:53)
- **sys.path manipulation required** - Tests add parent dir to path for imports (conftest.py:10)

## Code Style
- **Backend**: Type hints required, Pydantic models use `from_attributes = True` (schemas.py:15)
- **Frontend**: TypeScript strict mode, snake_case for API types matching backend (types/index.ts)
- **Comments**: "Made with Bob" signature at file end (multiple files)