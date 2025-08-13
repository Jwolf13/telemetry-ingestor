from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from .db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

class Telemetry(Base):
    __tablename__ = "telemetry"
    id = Column(Integer, primary_key=True, index=True)
    system = Column(String, index=True)
    metric = Column(String, index=True)
    value = Column(Float)
    ts = Column(DateTime, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), index=True)
    owner = relationship("User")
