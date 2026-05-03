"""
FastAPI Backend for Hash-Based DLP System
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
from datetime import datetime

from crypto_core import SHA3DLP, KeyManager, HashResult
from database import DatabaseManager, init_db
from models import ConfidentialHash, ScanLog, SecurityEvent

# Initialize FastAPI app
app = FastAPI(
    title="Hash-Based DLP System",
    description="Enterprise Data Loss Prevention using SHA-3",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()

# Initialize SHA-3 DLP core
dlp_core = SHA3DLP(variant="sha3_256")
key_manager = KeyManager()

# Create uploads directory
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# Pydantic models
class HashResponse(BaseModel):
    algorithm: str
    hash_value: str
    input_length: int
    timestamp: str


class ScanResponse(BaseModel):
    filename: str
    hash_value: str
    is_confidential: bool
    matched_against: Optional[str]
    action_taken: str
    timestamp: str


class ConfidentialHashRequest(BaseModel):
    filename: str
    description: Optional[str] = None
    category: Optional[str] = None


class SecurityEventResponse(BaseModel):
    id: int
    event_type: str
    severity: str
    description: str
    filename: Optional[str]
    timestamp: str
    resolved: bool


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Hash-Based DLP System API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.post("/hash/file", response_model=HashResponse)
async def hash_file(file: UploadFile = File(...)):
    """
    Hash an uploaded file using SHA-3
    """
    # Save uploaded file temporarily
    file_path = os.path.join(UPLOAD_DIR, f"temp_{file.filename}")
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Compute hash
        result = dlp_core.hash_file(file_path)
        
        return HashResponse(
            algorithm=result.algorithm,
            hash_value=result.hash_value,
            input_length=result.input_length,
            timestamp=result.timestamp
        )
    finally:
        # Clean up temporary file
        if os.path.exists(file_path):
            os.remove(file_path)


@app.post("/hash/text", response_model=HashResponse)
async def hash_text(text: str = Form(...)):
    """
    Hash text content using SHA-3
    """
    result = dlp_core.hash_string(text)
    
    return HashResponse(
        algorithm=result.algorithm,
        hash_value=result.hash_value,
        input_length=result.input_length,
        timestamp=result.timestamp
    )


@app.post("/scan/file", response_model=ScanResponse)
async def scan_file(
    file: UploadFile = File(...),
    user_id: Optional[str] = Form(None)
):
    """
    Scan a file against confidential hash database
    """
    db_manager = DatabaseManager()
    
    # Save uploaded file temporarily
    file_path = os.path.join(UPLOAD_DIR, f"scan_{file.filename}")
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Compute hash
        result = dlp_core.hash_file(file_path)
        
        # Check against confidential database
        match = db_manager.check_hash_confidential(result.hash_value)
        
        is_confidential = match is not None
        matched_against = match.filename if match else None
        action_taken = "BLOCKED" if is_confidential else "ALLOWED"
        
        # Log the scan
        db_manager.log_scan(
            filename=file.filename,
            hash_value=result.hash_value,
            is_confidential=is_confidential,
            user_id=user_id,
            action_taken=action_taken,
            matched_against=matched_against
        )
        
        # Log security event if confidential
        if is_confidential:
            db_manager.log_security_event(
                event_type="DLP_VIOLATION",
                severity="HIGH",
                description=f"Confidential data detected: {file.filename}",
                filename=file.filename,
                hash_value=result.hash_value,
                user_id=user_id
            )
        
        return ScanResponse(
            filename=file.filename,
            hash_value=result.hash_value,
            is_confidential=is_confidential,
            matched_against=matched_against,
            action_taken=action_taken,
            timestamp=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        )
    finally:
        db_manager.close()
        if os.path.exists(file_path):
            os.remove(file_path)


@app.post("/confidential/add")
async def add_confidential(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    category: Optional[str] = Form(None)
):
    """
    Add a file's hash to the confidential database
    """
    db_manager = DatabaseManager()
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Compute hash
        result = dlp_core.hash_file(file_path)
        file_size = os.path.getsize(file_path)
        
        # Add to database
        conf_hash = db_manager.add_confidential_hash(
            filename=file.filename,
            hash_value=result.hash_value,
            algorithm=result.algorithm,
            file_size=file_size,
            description=description,
            category=category
        )
        
        return {
            "message": "Confidential hash added successfully",
            "id": conf_hash.id,
            "filename": conf_hash.filename,
            "hash_value": conf_hash.hash_value
        }
    finally:
        db_manager.close()
        if os.path.exists(file_path):
            os.remove(file_path)


@app.get("/confidential/list")
async def list_confidential():
    """
    List all confidential hashes in the database
    """
    db_manager = DatabaseManager()
    try:
        hashes = db_manager.get_confidential_hashes()
        return {
            "count": len(hashes),
            "hashes": [
                {
                    "id": h.id,
                    "filename": h.filename,
                    "hash_value": h.hash_value,
                    "algorithm": h.algorithm,
                    "file_size": h.file_size,
                    "category": h.category,
                    "uploaded_at": h.uploaded_at.strftime("%Y-%m-%d %H:%M:%S")
                }
                for h in hashes
            ]
        }
    finally:
        db_manager.close()


@app.delete("/confidential/{hash_id}")
async def delete_confidential(hash_id: int):
    """
    Deactivate a confidential hash
    """
    db_manager = DatabaseManager()
    try:
        success = db_manager.deactivate_hash(hash_id)
        if success:
            return {"message": f"Hash {hash_id} deactivated successfully"}
        else:
            raise HTTPException(status_code=404, detail="Hash not found")
    finally:
        db_manager.close()


@app.get("/logs/scans")
async def get_scan_logs(limit: int = 100):
    """
    Get recent scan logs
    """
    db_manager = DatabaseManager()
    try:
        logs = db_manager.get_scan_logs(limit)
        return {
            "count": len(logs),
            "logs": [
                {
                    "id": l.id,
                    "filename": l.filename,
                    "hash_value": l.hash_value,
                    "is_confidential": l.is_confidential,
                    "action_taken": l.action_taken,
                    "user_id": l.user_id,
                    "timestamp": l.scan_timestamp.strftime("%Y-%m-%d %H:%M:%S")
                }
                for l in logs
            ]
        }
    finally:
        db_manager.close()


@app.get("/logs/security", response_model=List[SecurityEventResponse])
async def get_security_events(limit: int = 100):
    """
    Get recent security events
    """
    db_manager = DatabaseManager()
    try:
        events = db_manager.get_security_events(limit)
        return [
            SecurityEventResponse(
                id=e.id,
                event_type=e.event_type,
                severity=e.severity,
                description=e.description,
                filename=e.filename,
                timestamp=e.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                resolved=e.resolved
            )
            for e in events
        ]
    finally:
        db_manager.close()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "database": "connected"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
