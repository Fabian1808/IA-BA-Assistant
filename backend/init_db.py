"""
Database initialization script
Creates tables and sets up PostgreSQL connection
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/ai_ba_db")


def init_database():
    """Create all tables in the database"""
    try:
        # Create engine
        engine = create_engine(DATABASE_URL, echo=False)
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        print("✅ Database initialized successfully!")
        print(f"Database URL: {DATABASE_URL}")
        
        return engine
    
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        print("\nMake sure PostgreSQL is running and the connection string is correct.")
        print(f"Current DATABASE_URL: {DATABASE_URL}")
        return None


def get_session():
    """Get a database session"""
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


if __name__ == "__main__":
    init_database()
