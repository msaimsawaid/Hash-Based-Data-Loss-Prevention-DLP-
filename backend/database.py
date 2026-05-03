"""
Database Management Module
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from models import Base, ConfidentialHash, ScanLog, SecurityEvent
from typing import List, Optional
import os

# Database URL (SQLite for simplicity, can be changed to PostgreSQL/MySQL)
DATABASE_URL = "sqlite:///./dlp_system.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database and create tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class DatabaseManager:
    """Manager class for database operations"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def add_confidential_hash(
        self,
        filename: str,
        hash_value: str,
        algorithm: str,
        file_size: int,
        description: str = None,
        category: str = None
    ) -> ConfidentialHash:
        """Add a confidential hash to the database"""
        existing = self.db.query(ConfidentialHash).filter(
            ConfidentialHash.hash_value == hash_value
        ).first()
        
        if existing:
            return existing
        
        conf_hash = ConfidentialHash(
            filename=filename,
            hash_value=hash_value,
            algorithm=algorithm,
            file_size=file_size,
            description=description,
            category=category
        )
        self.db.add(conf_hash)
        self.db.commit()
        self.db.refresh(conf_hash)
        return conf_hash
    
    def get_confidential_hashes(self) -> List[ConfidentialHash]:
        """Get all active confidential hashes"""
        return self.db.query(ConfidentialHash).filter(
            ConfidentialHash.is_active == True
        ).all()
    
    def check_hash_confidential(self, hash_value: str) -> Optional[ConfidentialHash]:
        """Check if a hash matches any confidential data"""
        return self.db.query(ConfidentialHash).filter(
            ConfidentialHash.hash_value == hash_value,
            ConfidentialHash.is_active == True
        ).first()
    
    def log_scan(
        self,
        filename: str,
        hash_value: str,
        is_confidential: bool,
        user_id: str = None,
        action_taken: str = None,
        matched_against: str = None
    ) -> ScanLog:
        """Log a scan operation"""
        scan_log = ScanLog(
            filename=filename,
            hash_value=hash_value,
            is_confidential=is_confidential,
            user_id=user_id,
            action_taken=action_taken,
            matched_against=matched_against
        )
        self.db.add(scan_log)
        self.db.commit()
        self.db.refresh(scan_log)
        return scan_log
    
    def log_security_event(
        self,
        event_type: str,
        severity: str,
        description: str,
        filename: str = None,
        hash_value: str = None,
        user_id: str = None,
        ip_address: str = None
    ) -> SecurityEvent:
        """Log a security event"""
        event = SecurityEvent(
            event_type=event_type,
            severity=severity,
            description=description,
            filename=filename,
            hash_value=hash_value,
            user_id=user_id,
            ip_address=ip_address
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event
    
    def get_scan_logs(self, limit: int = 100) -> List[ScanLog]:
        """Get recent scan logs"""
        return self.db.query(ScanLog).order_by(
            ScanLog.scan_timestamp.desc()
        ).limit(limit).all()
    
    def get_security_events(self, limit: int = 100) -> List[SecurityEvent]:
        """Get recent security events"""
        return self.db.query(SecurityEvent).order_by(
            SecurityEvent.timestamp.desc()
        ).limit(limit).all()
    
    def deactivate_hash(self, hash_id: int) -> bool:
        """Deactivate a confidential hash"""
        conf_hash = self.db.query(ConfidentialHash).filter(
            ConfidentialHash.id == hash_id
        ).first()
        
        if conf_hash:
            conf_hash.is_active = False
            self.db.commit()
            return True
        return False
    
    def close(self):
        """Close database session"""
        self.db.close()
