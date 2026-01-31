import os
from sqlmodel import SQLModel, create_engine, Session, Field
from typing import Optional
from datetime import datetime, timedelta, timezone

# 1. บังคับเวลาไทย GMT+7
TH_TZ = timezone(timedelta(hours=7))

# 2. รองรับ DATABASE_URL จาก Render (ถ้าไม่มีจะใช้ sqlite)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///sleep_tool.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})

class SleepLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(default="Guest") 
    created_at: datetime = Field(default_factory=lambda: datetime.now(TH_TZ)) 
    notes: Optional[str] = None
    freshness_score: int = Field(ge=1, le=10)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session