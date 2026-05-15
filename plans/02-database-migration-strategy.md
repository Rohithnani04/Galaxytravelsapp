# Database Migration Strategy for Seat Classes

## Overview
This document details the step-by-step database migration strategy to add seat classes to the Galaxium Travels booking system while preserving all existing data and maintaining system availability.

## Current Schema

### Existing Tables
```sql
-- users table (no changes needed)
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL
);

-- flights table (will be modified)
CREATE TABLE flights (
    flight_id INTEGER PRIMARY KEY AUTOINCREMENT,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    departure_time TEXT NOT NULL,
    arrival_time TEXT NOT NULL,
    price INTEGER NOT NULL,
    seats_available INTEGER NOT NULL
);

-- bookings table (will be modified)
CREATE TABLE bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    flight_id INTEGER NOT NULL,
    status TEXT NOT NULL,
    booking_time TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (flight_id) REFERENCES flights(flight_id)
);
```

## Target Schema

### New/Modified Tables
```sql
-- seat_classes table (NEW)
CREATE TABLE seat_classes (
    seat_class_id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_id INTEGER NOT NULL,
    class_type TEXT NOT NULL,  -- 'economy', 'business', 'galaxium'
    price INTEGER NOT NULL,
    seats_available INTEGER NOT NULL,
    total_seats INTEGER NOT NULL,
    FOREIGN KEY (flight_id) REFERENCES flights(flight_id),
    UNIQUE(flight_id, class_type)  -- One entry per class per flight
);

-- bookings table (MODIFIED)
CREATE TABLE bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    flight_id INTEGER NOT NULL,
    seat_class_id INTEGER NOT NULL,  -- NEW COLUMN
    status TEXT NOT NULL,
    booking_time TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (flight_id) REFERENCES flights(flight_id),
    FOREIGN KEY (seat_class_id) REFERENCES seat_classes(seat_class_id)
);

-- flights table (UNCHANGED for backward compatibility)
-- Keep price and seats_available for legacy support
```

## Migration Steps

### Step 1: Create SeatClass Table
**File**: `booking_system_backend/migrations/001_create_seat_classes.py`

```python
def upgrade(db: Session):
    """Create seat_classes table"""
    db.execute("""
        CREATE TABLE seat_classes (
            seat_class_id INTEGER PRIMARY KEY AUTOINCREMENT,
            flight_id INTEGER NOT NULL,
            class_type TEXT NOT NULL,
            price INTEGER NOT NULL,
            seats_available INTEGER NOT NULL,
            total_seats INTEGER NOT NULL,
            FOREIGN KEY (flight_id) REFERENCES flights(flight_id),
            UNIQUE(flight_id, class_type)
        )
    """)
    db.commit()

def downgrade(db: Session):
    """Rollback: Drop seat_classes table"""
    db.execute("DROP TABLE IF EXISTS seat_classes")
    db.commit()
```

### Step 2: Populate SeatClass Data
**File**: `booking_system_backend/migrations/002_populate_seat_classes.py`

```python
def upgrade(db: Session):
    """Populate seat_classes from existing flights"""
    from models import Flight
    
    flights = db.query(Flight).all()
    
    for flight in flights:
        # Calculate seat distribution (50/35/15%)
        total_seats = flight.seats_available
        economy_seats = int(total_seats * 0.50)
        business_seats = int(total_seats * 0.35)
        galaxium_seats = total_seats - economy_seats - business_seats  # Remainder
        
        # Use existing price as Economy baseline
        economy_price = flight.price
        business_price = int(economy_price * 1.5)
        galaxium_price = int(economy_price * 3)
        
        # Create seat class entries
        seat_classes = [
            {
                'flight_id': flight.flight_id,
                'class_type': 'economy',
                'price': economy_price,
                'seats_available': economy_seats,
                'total_seats': economy_seats
            },
            {
                'flight_id': flight.flight_id,
                'class_type': 'business',
                'price': business_price,
                'seats_available': business_seats,
                'total_seats': business_seats
            },
            {
                'flight_id': flight.flight_id,
                'class_type': 'galaxium',
                'price': galaxium_price,
                'seats_available': galaxium_seats,
                'total_seats': galaxium_seats
            }
        ]
        
        for sc in seat_classes:
            db.execute("""
                INSERT INTO seat_classes 
                (flight_id, class_type, price, seats_available, total_seats)
                VALUES (:flight_id, :class_type, :price, :seats_available, :total_seats)
            """, sc)
    
    db.commit()

def downgrade(db: Session):
    """Rollback: Clear seat_classes data"""
    db.execute("DELETE FROM seat_classes")
    db.commit()
```

### Step 3: Add seat_class_id to Bookings
**File**: `booking_system_backend/migrations/003_add_seat_class_to_bookings.py`

```python
def upgrade(db: Session):
    """Add seat_class_id column to bookings (nullable initially)"""
    # SQLite doesn't support ALTER COLUMN, so we need to recreate the table
    
    # 1. Create new bookings table with seat_class_id
    db.execute("""
        CREATE TABLE bookings_new (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            flight_id INTEGER NOT NULL,
            seat_class_id INTEGER,  -- Nullable initially
            status TEXT NOT NULL,
            booking_time TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (flight_id) REFERENCES flights(flight_id),
            FOREIGN KEY (seat_class_id) REFERENCES seat_classes(seat_class_id)
        )
    """)
    
    # 2. Copy existing data
    db.execute("""
        INSERT INTO bookings_new 
        (booking_id, user_id, flight_id, seat_class_id, status, booking_time)
        SELECT booking_id, user_id, flight_id, NULL, status, booking_time
        FROM bookings
    """)
    
    # 3. Drop old table
    db.execute("DROP TABLE bookings")
    
    # 4. Rename new table
    db.execute("ALTER TABLE bookings_new RENAME TO bookings")
    
    db.commit()

def downgrade(db: Session):
    """Rollback: Remove seat_class_id column"""
    # Recreate without seat_class_id
    db.execute("""
        CREATE TABLE bookings_new (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            flight_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            booking_time TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (flight_id) REFERENCES flights(flight_id)
        )
    """)
    
    db.execute("""
        INSERT INTO bookings_new 
        (booking_id, user_id, flight_id, status, booking_time)
        SELECT booking_id, user_id, flight_id, status, booking_time
        FROM bookings
    """)
    
    db.execute("DROP TABLE bookings")
    db.execute("ALTER TABLE bookings_new RENAME TO bookings")
    db.commit()
```

### Step 4: Assign Existing Bookings to Economy Class
**File**: `booking_system_backend/migrations/004_assign_bookings_to_economy.py`

```python
def upgrade(db: Session):
    """Assign all existing bookings to Economy class"""
    
    # For each booking, find the Economy seat class for its flight
    db.execute("""
        UPDATE bookings
        SET seat_class_id = (
            SELECT seat_class_id 
            FROM seat_classes 
            WHERE seat_classes.flight_id = bookings.flight_id 
            AND seat_classes.class_type = 'economy'
        )
        WHERE seat_class_id IS NULL
    """)
    
    db.commit()

def downgrade(db: Session):
    """Rollback: Clear seat_class_id assignments"""
    db.execute("UPDATE bookings SET seat_class_id = NULL")
    db.commit()
```

### Step 5: Make seat_class_id Non-Nullable
**File**: `booking_system_backend/migrations/005_make_seat_class_required.py`

```python
def upgrade(db: Session):
    """Make seat_class_id non-nullable"""
    
    # Verify all bookings have seat_class_id
    result = db.execute(
        "SELECT COUNT(*) FROM bookings WHERE seat_class_id IS NULL"
    ).fetchone()
    
    if result[0] > 0:
        raise Exception(f"Cannot proceed: {result[0]} bookings still have NULL seat_class_id")
    
    # Recreate table with NOT NULL constraint
    db.execute("""
        CREATE TABLE bookings_new (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            flight_id INTEGER NOT NULL,
            seat_class_id INTEGER NOT NULL,  -- Now NOT NULL
            status TEXT NOT NULL,
            booking_time TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (flight_id) REFERENCES flights(flight_id),
            FOREIGN KEY (seat_class_id) REFERENCES seat_classes(seat_class_id)
        )
    """)
    
    db.execute("""
        INSERT INTO bookings_new 
        SELECT * FROM bookings
    """)
    
    db.execute("DROP TABLE bookings")
    db.execute("ALTER TABLE bookings_new RENAME TO bookings")
    
    db.commit()

def downgrade(db: Session):
    """Rollback: Make seat_class_id nullable again"""
    # Same process as step 3
    pass
```

## Migration Execution

### Manual Execution Script
**File**: `booking_system_backend/run_migrations.py`

```python
from db import SessionLocal
from migrations import (
    create_seat_classes,
    populate_seat_classes,
    add_seat_class_to_bookings,
    assign_bookings_to_economy,
    make_seat_class_required
)

def run_migrations():
    """Execute all migrations in order"""
    db = SessionLocal()
    
    try:
        print("Step 1: Creating seat_classes table...")
        create_seat_classes.upgrade(db)
        
        print("Step 2: Populating seat_classes data...")
        populate_seat_classes.upgrade(db)
        
        print("Step 3: Adding seat_class_id to bookings...")
        add_seat_class_to_bookings.upgrade(db)
        
        print("Step 4: Assigning existing bookings to Economy...")
        assign_bookings_to_economy.upgrade(db)
        
        print("Step 5: Making seat_class_id required...")
        make_seat_class_required.upgrade(db)
        
        print("✓ All migrations completed successfully!")
        
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        print("Rolling back...")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    run_migrations()
```

## Data Validation

### Post-Migration Checks
```python
def validate_migration(db: Session):
    """Verify migration completed successfully"""
    
    # Check 1: All flights have 3 seat classes
    result = db.execute("""
        SELECT flight_id, COUNT(*) as class_count
        FROM seat_classes
        GROUP BY flight_id
        HAVING class_count != 3
    """).fetchall()
    
    if result:
        raise Exception(f"Flights with incorrect class count: {result}")
    
    # Check 2: All bookings have seat_class_id
    result = db.execute("""
        SELECT COUNT(*) FROM bookings WHERE seat_class_id IS NULL
    """).fetchone()
    
    if result[0] > 0:
        raise Exception(f"{result[0]} bookings missing seat_class_id")
    
    # Check 3: Seat totals match original flight capacity
    result = db.execute("""
        SELECT 
            f.flight_id,
            f.seats_available as original_seats,
            SUM(sc.total_seats) as total_class_seats
        FROM flights f
        JOIN seat_classes sc ON f.flight_id = sc.flight_id
        GROUP BY f.flight_id
        HAVING original_seats != total_class_seats
    """).fetchall()
    
    if result:
        raise Exception(f"Seat count mismatches: {result}")
    
    print("✓ All validation checks passed!")
```

## Rollback Strategy

### Complete Rollback
```python
def rollback_all_migrations(db: Session):
    """Rollback all migrations in reverse order"""
    
    try:
        print("Rolling back step 5...")
        make_seat_class_required.downgrade(db)
        
        print("Rolling back step 4...")
        assign_bookings_to_economy.downgrade(db)
        
        print("Rolling back step 3...")
        add_seat_class_to_bookings.downgrade(db)
        
        print("Rolling back step 2...")
        populate_seat_classes.downgrade(db)
        
        print("Rolling back step 1...")
        create_seat_classes.downgrade(db)
        
        print("✓ Rollback completed successfully!")
        
    except Exception as e:
        print(f"✗ Rollback failed: {e}")
        raise
```

## Testing Strategy

### Pre-Migration Tests
1. Backup database
2. Count existing records (users, flights, bookings)
3. Record sample booking IDs for verification

### Post-Migration Tests
1. Verify record counts unchanged
2. Verify sample bookings still accessible
3. Run validation checks
4. Test new booking with seat class
5. Test cancellation with seat class

### Test Script
```python
def test_migration():
    """Test migration process"""
    db = SessionLocal()
    
    # Pre-migration state
    pre_flight_count = db.query(Flight).count()
    pre_booking_count = db.query(Booking).count()
    
    # Run migration
    run_migrations()
    
    # Post-migration state
    post_flight_count = db.query(Flight).count()
    post_booking_count = db.query(Booking).count()
    
    # Verify counts
    assert pre_flight_count == post_flight_count
    assert pre_booking_count == post_booking_count
    
    # Verify seat classes created
    seat_class_count = db.query(SeatClass).count()
    assert seat_class_count == pre_flight_count * 3
    
    # Run validation
    validate_migration(db)
    
    print("✓ Migration test passed!")
```

## Deployment Checklist

- [ ] Backup production database
- [ ] Test migration on copy of production data
- [ ] Verify all validation checks pass
- [ ] Schedule maintenance window
- [ ] Run migration script
- [ ] Verify data integrity
- [ ] Test booking functionality
- [ ] Monitor for errors
- [ ] Have rollback script ready

## Notes

### SQLite Limitations
- No `ALTER COLUMN` support - must recreate tables
- Foreign keys must be enabled: `PRAGMA foreign_keys = ON`
- Transactions are critical for data integrity

### Performance Considerations
- Migration should complete in seconds for typical dataset
- For large datasets (>10k flights), consider batching
- Index creation may be needed post-migration

### Backward Compatibility
- Keep `Flight.price` and `Flight.seats_available` for legacy queries
- Update these fields when seat classes change (optional)
- Deprecate gradually if needed

---
*Made with Bob*