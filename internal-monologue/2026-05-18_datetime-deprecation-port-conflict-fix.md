# DateTime Deprecation and Port Conflict Fix

**Date**: 2026-05-18  
**Issues**: Deprecated datetime.utcnow() warning and port 8080 conflict

## Problems Identified

### 1. Deprecated datetime.utcnow()
**Location**: `booking_system_backend/seed.py:94`  
**Warning**: `datetime.datetime.utcnow() is deprecated and scheduled for removal in a future version`

**Root Cause**: Python 3.12+ deprecated `datetime.utcnow()` in favor of timezone-aware datetime objects using `datetime.now(UTC)`.

**Fix Applied**:
- Added `UTC` to datetime import: `from datetime import datetime, timedelta, UTC`
- Replaced `now = datetime.utcnow()` with `now = datetime.now(UTC)` on line 94

### 2. Port 8080 Already in Use
**Error**: `[Errno 10048] error while attempting to bind on address ('0.0.0.0', 8080)`  
**Cause**: Previous server instance still running on port 8080

**Resolution Instructions for User**:
```powershell
# Find process using port 8080
netstat -ano | findstr :8080

# Kill the process (replace <PID> with actual process ID)
taskkill /PID <PID> /F

# Then restart server
python server.py
```

## Changes Made
- **seed.py**: Updated datetime import and usage to use timezone-aware UTC datetime
- **No server.py changes**: Port remains 8080 as per project standard

## Testing
User should verify:
1. No deprecation warning when running `python seed.py`
2. Server starts successfully after killing existing process
3. Database seeding works correctly with new datetime format

// Made with Bob