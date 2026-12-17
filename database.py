from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# All data is stored in this one file
DATABASE_URL = "sqlite:///./product.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


# Opens a database session for one request, then closes it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
