"""
Database Models for DLP System
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class ConfidentialHash(Base):
    """Model for storing hashes of confidential documents"""
    __tablename__ = "confidential_hashes"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    hash_value = Column(String(128), unique=True, nullable=False, index=True)
    algorithm = Column(String(50), nullable=False)
    file_size = Column(Integer)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    description = Column(Text)
    category = Column(String(100))
    is_active = Column(Boolean, default=True)


class ScanLog(Base):
    """Model for logging DLP scan operations"""
    __tablename__ = "scan_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    hash_value = Column(String(128), nullable=False)
    is_confidential = Column(Boolean, nullable=False)
    scan_timestamp = Column(DateTime, default=datetime.utcnow)
    user_id = Column(String(100))
    action_taken = Column(String(100))
    matched_against = Column(String(255))


class SecurityEvent(Base):
    """Model for logging security events and violations"""
    __tablename__ = "security_events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    description = Column(Text)
    filename = Column(String(255))
    hash_value = Column(String(128))
    user_id = Column(String(100))
    ip_address = Column(String(45))
    timestamp = Column(DateTime, default=datetime.utcnow)
    resolved = Column(Boolean, default=False)
