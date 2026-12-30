from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from database import Base


class Admin(Base):
    __tablename__ = "admins"

    id       = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email    = Column(String(200), unique=True, nullable=False)
    password = Column(String(500), nullable=False)


class Instance(Base):
    __tablename__ = "instances"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(200), nullable=False)
    type        = Column(String(100), nullable=False)
    region      = Column(String(100), nullable=False)
    cpu         = Column(Float,       nullable=False)
    ram_gb      = Column(Float,       nullable=False)
    cost_per_hr = Column(Float,       nullable=False)
    status      = Column(String(50),  nullable=False, default="running")
    uptime_hrs  = Column(Float,       nullable=False, default=0.0)
    created_at  = Column(DateTime,    server_default=func.now())
    