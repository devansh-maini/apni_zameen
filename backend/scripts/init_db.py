"""
Database initialization script.
Creates all tables and optionally loads sample data.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.database import engine, Base, init_db
from app.models import Parcel, LandRecord, Discrepancy, ChangeLog


def main():
    """Initialize database tables."""
    # Enable PostGIS extension (required for geometry columns) - Only for PostgreSQL
    if engine.dialect.name == "postgresql":
        with engine.connect() as conn:
            try:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
                conn.commit()
                print("PostGIS extension enabled successfully")
            except Exception as e:
                print(f"Note: Could not enable PostGIS extension: {e}")
    print("Initializing database...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("✓ Database tables created successfully!")
    print("\nTables created:")
    for table in Base.metadata.tables:
        print(f"  - {table}")


if __name__ == "__main__":
    main()
