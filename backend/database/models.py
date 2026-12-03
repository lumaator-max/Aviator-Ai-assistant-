from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, UniqueConstraint
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = __import__('os').getenv('DATABASE_URL', 'sqlite:///./aviator.db')
connect_args = {'check_same_thread': False} if DATABASE_URL.startswith('sqlite') else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

class Base(DeclarativeBase): pass

class Round(Base):
    __tablename__ = 'rounds'
    __table_args__ = (UniqueConstraint('round_id', name='uq_round_id'),)
    id = Column(Integer, primary_key=True)
    round_id = Column(String, unique=True, index=True, nullable=False)
    multiplier = Column(Float, nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)

class Prediction(Base):
    __tablename__ = 'predictions'
    id = Column(Integer, primary_key=True)
    threshold = Column(Float, nullable=False)
    model_probability = Column(Float, nullable=False)
    baseline_probability = Column(Float, nullable=False)
    predicted_at = Column(DateTime, nullable=False, index=True)
    resolved = Column(Integer, default=0)
    actual_multiplier = Column(Float, nullable=True)
    outcome = Column(Integer, nullable=True)

Base.metadata.create_all(engine)
