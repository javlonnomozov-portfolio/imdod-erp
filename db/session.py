from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from config import config

# Async uchun (keyingi bosqichda ishlatamiz)
# from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

engine = create_engine(config.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Database sessiyasini olish"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Async versiyasi (keyinchalik ishlatish uchun):
# async_engine = create_async_engine(
#     config.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
#     echo=True
# )
# AsyncSessionLocal = sessionmaker(
#     async_engine, class_=AsyncSession, expire_on_commit=False
# )