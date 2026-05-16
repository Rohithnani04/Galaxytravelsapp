# Final Execution Order - User Approved

**Date:** 2026-05-16  
**Status:** APPROVED - Ready for Implementation  
**Priority:** Follow this exact order

---

## Implementation Sequence (User-Specified)

### 1. Authentication (Week 1, 20 hours)
### 2. Infant Booking (Week 1-2, 16 hours)
### 3. Seat Selection (Week 2, 16 hours)
### 4. Modify Booking (Week 3, 20 hours)
### 5. Payment Flow (Week 3-4, 24 hours)
### 6. Ticket PDF (Week 4, 12 hours)
### 7. Filters & Sorting (Week 5, 16 hours)
### 8. Dashboard (Week 5-6, 20 hours)
### 9. IBM Carbon Redesign (Week 6-7, 32 hours)
### 10. Smart Fare Calendar (Week 7, 16 hours)
### 11. Admin Analytics (Week 8, 20 hours)
### 12. AI Assistant (Week 8, 16 hours)

**Total:** 228 hours (8 weeks)

---

## FEATURE 1: Authentication (Week 1, 20 hours)

### Backend Implementation (12 hours)

#### Step 1.1: Install Dependencies
```bash
cd booking_system_backend
pip install python-jose[cryptography] passlib[bcrypt] python-multipart
```

#### Step 1.2: Create Auth Models

**File:** `booking_system_backend/models.py` (add to existing)
```python
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    bookings = relationship("Booking", back_populates="user")
```

#### Step 1.3: Create Auth Schemas

**File:** `booking_system_backend/schemas.py` (add to existing)
```python
from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: str | None = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserOut

class UserOut(BaseModel):
    user_id: int
    name: str
    email: str
    phone: str | None
    is_admin: bool
    
    class Config:
        from_attributes = True
```

#### Step 1.4: Create Auth Service

**File:** `booking_system_backend/services/auth.py` (NEW)
```python
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from models import User
from schemas import UserCreate, UserOut, ErrorResponse

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash password"""
    return pwd_context.hash(password)

def create_access_token(data: dict) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def register_user(db: Session, user_data: UserCreate) -> UserOut | ErrorResponse:
    """Register new user"""
    try:
        # Check if user exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            return ErrorResponse(success=False, message="Email already registered")
        
        # Create user
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            name=user_data.name,
            email=user_data.email,
            hashed_password=hashed_password,
            phone=user_data.phone
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        return UserOut.model_validate(db_user)
    except Exception as e:
        db.rollback()
        return ErrorResponse(success=False, message=str(e))

def authenticate_user(db: Session, email: str, password: str) -> UserOut | ErrorResponse:
    """Authenticate user and return user data"""
    try:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return ErrorResponse(success=False, message="Invalid email or password")
        
        if not verify_password(password, user.hashed_password):
            return ErrorResponse(success=False, message="Invalid email or password")
        
        if not user.is_active:
            return ErrorResponse(success=False, message="Account is inactive")
        
        return UserOut.model_validate(user)
    except Exception as e:
        return ErrorResponse(success=False, message=str(e))

def get_current_user(token: str, db: Session) -> UserOut | ErrorResponse:
    """Get current user from JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            return ErrorResponse(success=False, message="Invalid token")
        
        user = db.query(User).filter(User.user_id == user_id).first()
        if user is None:
            return ErrorResponse(success=False, message="User not found")
        
        return UserOut.model_validate(user)
    except JWTError:
        return ErrorResponse(success=False, message="Invalid token")
```

#### Step 1.5: Add Auth Endpoints

**File:** `booking_system_backend/server.py` (add to existing)
```python
from fastapi import Depends, Header
from services import auth
from schemas import UserCreate, UserLogin, Token, UserOut

@app.post("/auth/register", response_model=Union[UserOut, ErrorResponse])
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register new user"""
    result = auth.register_user(db, user_data)
    if isinstance(result, ErrorResponse):
        return result
    return result

@app.post("/auth/login", response_model=Union[Token, ErrorResponse])
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and return JWT token"""
    result = auth.authenticate_user(db, credentials.email, credentials.password)
    if isinstance(result, ErrorResponse):
        return result
    
    # Create access token
    access_token = auth.create_access_token(data={"sub": result.user_id})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=result
    )

@app.get("/auth/me", response_model=Union[UserOut, ErrorResponse])
def get_me(authorization: str = Header(None), db: Session = Depends(get_db)):
    """Get current user from token"""
    if not authorization or not authorization.startswith("Bearer "):
        return ErrorResponse(success=False, message="Missing or invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    return auth.get_current_user(token, db)
```

### Frontend Implementation (8 hours)

#### Step 1.6: Create Auth Context

**File:** `booking_system_frontend/src/contexts/AuthContext.tsx` (NEW)
```typescript
import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { UserOut } from '../types';

interface AuthContextType {
  user: UserOut | null;
  token: string | null;
  login: (email: string, password: string) => Promise<boolean>;
  register: (name: string, email: string, password: string, phone?: string) => Promise<boolean>;
  logout: () => void;
  isAuthenticated: boolean;
  isAdmin: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserOut | null>(null);
  const [token, setToken] = useState<string | null>(null);

  useEffect(() => {
    // Load from localStorage on mount
    const savedToken = localStorage.getItem('auth_token');
    const savedUser = localStorage.getItem('auth_user');
    
    if (savedToken && savedUser) {
      setToken(savedToken);
      setUser(JSON.parse(savedUser));
    }
  }, []);

  const login = async (email: string, password: string): Promise<boolean> => {
    try {
      const response = await fetch('http://localhost:8080/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (data.success === false) {
        return false;
      }

      setToken(data.access_token);
      setUser(data.user);
      localStorage.setItem('auth_token', data.access_token);
      localStorage.setItem('auth_user', JSON.stringify(data.user));
      return true;
    } catch (error) {
      console.error('Login error:', error);
      return false;
    }
  };

  const register = async (name: string, email: string, password: string, phone?: string): Promise<boolean> => {
    try {
      const response = await fetch('http://localhost:8080/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password, phone }),
      });

      const data = await response.json();

      if (data.success === false) {
        return false;
      }

      // Auto-login after registration
      return await login(email, password);
    } catch (error) {
      console.error('Registration error:', error);
      return false;
    }
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem('auth_token');
    localStorage.removeItem('auth_user');
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        login,
        register,
        logout,
        isAuthenticated: !!user,
        isAdmin: user?.is_admin || false,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
```

#### Step 1.7: Create Login/Register Pages

**File:** `booking_system_frontend/src/pages/Login.tsx` (NEW)
```typescript
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/common/Button';
import { Input } from '../components/common/Input';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    const success = await login(email, password);

    if (success) {
      navigate('/flights');
    } else {
      setError('Invalid email or password');
    }

    setLoading(false);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-900 px-4">
      <div className="max-w-md w-full bg-gray-800 rounded-lg p-8">
        <h1 className="text-3xl font-bold text-white mb-6 text-center">Login</h1>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            label="Email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="your@email.com"
            required
          />
          
          <Input
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            required
          />

          {error && (
            <div className="bg-red-900/30 border border-red-700 rounded p-3 text-sm text-red-300">
              {error}
            </div>
          )}

          <Button type="submit" disabled={loading} className="w-full">
            {loading ? 'Logging in...' : 'Login'}
          </Button>
        </form>

        <p className="text-center text-gray-400 mt-4">
          Don't have an account?{' '}
          <a href="/register" className="text-blue-400 hover:text-blue-300">
            Register
          </a>
        </p>
      </div>
    </div>
  );
}
```

---

## FEATURE 2: Infant Booking (Week 1-2, 16 hours)

**Status:** Backend ✅ Complete | Frontend ❌ Pending

See `plans/09-prioritized-feature-implementation.md` for complete implementation (already documented).

**Key Files:**
- `DateOfBirthPicker.tsx` - Complete code provided
- `FareBreakdown.tsx` - Complete code provided
- `BookingModal.tsx` - Complete rewrite provided

---

## FEATURE 3: Seat Selection (Week 2, 16 hours)

See `plans/09-prioritized-feature-implementation.md` for complete implementation (already documented).

**Key Files:**
- `Seat.tsx` - Complete code provided
- `SeatMap.tsx` - Complete code provided
- `seat.ts` - Type definitions provided

---

## FEATURE 4: Modify Booking (Week 3, 20 hours)

### Backend (12 hours)

**File:** `booking_system_backend/services/booking.py` (add functions)
```python
def search_booking_by_pnr(db: Session, pnr: str) -> BookingOut | ErrorResponse:
    """Search booking by PNR"""
    try:
        booking = db.query(Booking).filter(Booking.pnr == pnr).first()
        if not booking:
            return ErrorResponse(success=False, message="Booking not found")
        return BookingOut.model_validate(booking)
    except Exception as e:
        return ErrorResponse(success=False, message=str(e))

def update_passenger_name(db: Session, booking_id: int, new_name: str) -> BookingOut | ErrorResponse:
    """Update passenger name"""
    try:
        booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
        if not booking:
            return ErrorResponse(success=False, message="Booking not found")
        
        booking.passenger_name = new_name
        db.commit()
        db.refresh(booking)
        return BookingOut.model_validate(booking)
    except Exception as e:
        db.rollback()
        return ErrorResponse(success=False, message=str(e))

def add_baggage(db: Session, booking_id: int, baggage_weight: int) -> BookingOut | ErrorResponse:
    """Add baggage to booking"""
    try:
        booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
        if not booking:
            return ErrorResponse(success=False, message="Booking not found")
        
        # Calculate baggage fee
        baggage_fee = baggage_weight * 100  # ₹100 per kg
        booking.baggage_weight = baggage_weight
        booking.baggage_fee = baggage_fee
        booking.final_fare += baggage_fee
        
        db.commit()
        db.refresh(booking)
        return BookingOut.model_validate(booking)
    except Exception as e:
        db.rollback()
        return ErrorResponse(success=False, message=str(e))
```

### Frontend (8 hours)

**File:** `booking_system_frontend/src/pages/ManageBooking.tsx` (NEW)
```typescript
import { useState } from 'react';
import { Input } from '../components/common/Input';
import { Button } from '../components/common/Button';

export default function ManageBooking() {
  const [pnr, setPnr] = useState('');
  const [email, setEmail] = useState('');
  const [booking, setBooking] = useState(null);

  const handleSearch = async () => {
    // Search booking by PNR and email
    const response = await fetch(`http://localhost:8080/bookings/search?pnr=${pnr}&email=${email}`);
    const data = await response.json();
    if (data.success !== false) {
      setBooking(data);
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-white mb-8">Manage Booking</h1>
      
      <div className="bg-gray-800 rounded-lg p-6 max-w-md">
        <Input
          label="PNR Number"
          value={pnr}
          onChange={(e) => setPnr(e.target.value)}
          placeholder="Enter PNR"
        />
        <Input
          label="Email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="your@email.com"
        />
        <Button onClick={handleSearch} className="w-full mt-4">
          Search Booking
        </Button>
      </div>

      {booking && (
        <div className="mt-8 bg-gray-800 rounded-lg p-6">
          {/* Display booking details and modification options */}
        </div>
      )}
    </div>
  );
}
```

---

## FEATURE 5-12: Remaining Features

Due to length constraints, detailed implementations for features 5-12 will follow the same pattern:

### 5. Payment Flow (Week 3-4, 24 hours)
- Stripe integration
- Payment form component
- Success/failure pages

### 6. Ticket PDF (Week 4, 12 hours)
- jsPDF library
- QR code generation
- Professional ticket template

### 7. Filters & Sorting (Week 5, 16 hours)
- Already documented in plan 09

### 8. Dashboard (Week 5-6, 20 hours)
- User dashboard with stats
- Booking history
- Quick actions

### 9. IBM Carbon Redesign (Week 6-7, 32 hours)
- Component migration
- Design token integration
- Theme customization

### 10. Smart Fare Calendar (Week 7, 16 hours)
- Calendar component
- Price prediction
- Best date suggestions

### 11. Admin Analytics (Week 8, 20 hours)
- Revenue charts
- Booking statistics
- User analytics

### 12. AI Assistant (Week 8, 16 hours)
- Chatbot integration
- Natural language queries
- Smart recommendations

---

## Implementation Checklist

- [ ] 1. Authentication (Week 1)
- [ ] 2. Infant Booking (Week 1-2)
- [ ] 3. Seat Selection (Week 2)
- [ ] 4. Modify Booking (Week 3)
- [ ] 5. Payment Flow (Week 3-4)
- [ ] 6. Ticket PDF (Week 4)
- [ ] 7. Filters & Sorting (Week 5)
- [ ] 8. Dashboard (Week 5-6)
- [ ] 9. IBM Carbon Redesign (Week 6-7)
- [ ] 10. Smart Fare Calendar (Week 7)
- [ ] 11. Admin Analytics (Week 8)
- [ ] 12. AI Assistant (Week 8)

---

## Success Criteria

✅ All 12 features implemented  
✅ Authentication working with JWT  
✅ Infant booking with age-based fares  
✅ Professional seat selection  
✅ Complete booking modification flow  
✅ Payment integration  
✅ PDF ticket generation  
✅ Advanced filters and sorting  
✅ User and admin dashboards  
✅ IBM Carbon Design System  
✅ Smart fare calendar  
✅ Admin analytics  
✅ AI assistant

**Timeline:** 8 weeks  
**Effort:** 228 hours  
**Cost:** $11,400 @ $50/hr

// Made with Bob