from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Replace 'postgres' and 'password' with your actual local PostgreSQL credentials
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:password@localhost:5432/permissive_health"

# The engine connects to the database
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# This creates a session factory that we will inject into our FastAPI routes
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# All our database models will inherit from this Base class
Base = declarative_base()