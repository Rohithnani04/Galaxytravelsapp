# Port 8080 Conflict Resolution

## Issue
Backend server failed to start with error:
```
ERROR: [Errno 10048] error while attempting to bind on address ('0.0.0.0', 8080): 
[winerror 10048] only one usage of each socket address (protocol/network address/port) 
is normally permitted
```

## Root Cause
Port 8080 was already in use by a previous instance of the server (PID 33312).

## Resolution Steps
1. Identified process using port 8080: `netstat -ano | findstr :8080`
2. Terminated conflicting process: `taskkill /F /PID 33312`
3. Restarted server with PowerShell syntax: `cd booking_system_backend; python server.py`

## Result
Server now running successfully on http://0.0.0.0:8080

## Notes
- PowerShell uses `;` for command chaining, not `&&`
- Always check for existing processes before starting server
- Use `netstat -ano | findstr :PORT` to identify port conflicts on Windows

// Made with Bob