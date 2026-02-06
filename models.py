from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

class Settings(Base):
    __tablename__ = 'settings'
    id = Column(Integer, primary_key=True)
    sauce_username = Column(String)
    sauce_access_key = Column(String)
    api_region = Column(String, default="eu-central-1") # defaulting to EU as seen in original code

class Device(Base):
    __tablename__ = 'devices'
    descriptor = Column(String, primary_key=True)
    name = Column(String)
    os = Column(String)
    os_version = Column(String)
    api_level = Column(Integer, nullable=True)
    is_private = Column(Boolean, default=True)
    is_tablet = Column(Boolean, default=False)
    manufacturer = Column(String, nullable=True)
    
    logs = relationship("DeviceStatusLog", back_populates="device", order_by="DeviceStatusLog.timestamp")

class DeviceStatusLog(Base):
    __tablename__ = 'device_status_logs'
    id = Column(Integer, primary_key=True)
    device_descriptor = Column(String, ForeignKey('devices.descriptor'))
    status = Column(String) # e.g., AVAILABLE, IN_USE, OFFLINE
    timestamp = Column(DateTime, default=datetime.utcnow)
    duration_seconds = Column(Integer, nullable=True) # Duration of THIS status state, updated when status changes? Or duration of previous?
    # Strategy: When state changes, we close the previous log entry by calculating duration, and create a new one.
    
    device = relationship("Device", back_populates="logs")

# Database setup
engine = create_engine('sqlite:///rdc_monitor.db', echo=False)
Session = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(engine)
