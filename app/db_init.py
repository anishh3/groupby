"""
Database initialization script
"""

from app.database import engine, Base
from app.models import (
    Deal,
    UserIntent,
    SettlementEvent,
    RefundEvent
)


def init_db():
    """
    Initialize the database by creating all tables
    """
    print("Initializing database...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("Database initialized successfully!")
    print("Tables created:")
    print("  - deals")
    print("  - user_intents")
    print("  - settlement_events")
    print("  - refund_events")


def reset_db():
    """
    Drop all tables and recreate them (WARNING: This deletes all data)
    """
    print("WARNING: Dropping all tables...")
    
    # Drop all tables
    Base.metadata.drop_all(bind=engine)
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("Database reset successfully!")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "reset":
        reset_db()
    else:
        init_db()

