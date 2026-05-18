"""
Database Reset Script
Closes all connections and recreates the database with proper schema.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from db import engine, SessionLocal
from models import Base
import time

def reset_database():
    """Reset the database by closing connections and recreating schema."""
    print("Closing all database connections...")
    
    # Close the engine's connection pool
    engine.dispose()
    
    # Wait a moment for connections to close
    time.sleep(1)
    
    # Get the database file path
    db_path = Path(__file__).parent / "booking.db"
    
    # Try to remove the database file
    if db_path.exists():
        try:
            os.remove(db_path)
            print(f"[OK] Deleted old database: {db_path}")
        except PermissionError:
            print(f"[ERROR] Cannot delete {db_path} - file is still locked")
            print("  Please ensure no processes are using the database:")
            print("  1. Stop the backend server (Ctrl+C)")
            print("  2. Close any database browser tools")
            print("  3. Try again")
            return False
    
    # Recreate the database with new schema
    print("Creating new database with updated schema...")
    Base.metadata.create_all(bind=engine)
    print("[OK] Database schema created successfully")
    
    return True

if __name__ == "__main__":
    if reset_database():
        print("\n[OK] Database reset complete!")
        print("Run 'python seed.py' to populate with demo data")
    else:
        print("\n[ERROR] Database reset failed")
        sys.exit(1)

# Made with Bob