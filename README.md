# Hash-Based Data Loss Prevention (DLP) System

A cryptographic system for detecting and preventing unauthorized transmission of confidential documents using SHA-3 (Keccak) hashing.

## Project Overview

This project implements an enterprise-grade Data Loss Prevention system that uses SHA-3 cryptographic hashing to detect confidential documents in real-time. The system prevents employees from leaking sensitive data via email, cloud uploads, or other unauthorized channels.

**Algorithm**: SHA-3 (Keccak)  
**Application Scenario**: Enterprise system preventing employees from leaking confidential documents via email or cloud uploads

## Features

- **SHA-3 Cryptographic Hashing**: Secure 256-bit hashing using the SHA-3 (Keccak) standard
- **Real-time File Scanning**: Instant detection of confidential documents
- **Confidential Database**: Centralized registry of protected document hashes
- **Comprehensive Logging**: Audit trails for all scans and security events
- **User Dashboard**: Intuitive Streamlit interface for monitoring and management
- **Security Evaluation**: Built-in attack simulation and security testing
- **REST API**: Full-featured API for integration with enterprise systems

## System Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Browser   │────▶│  Streamlit  │────▶│  FastAPI    │
│  (Frontend) │     │  Frontend   │     │   Backend   │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                             │
                                    ┌────────▼────────┐
                                    │   SHA-3 Core    │
                                    │  (Keccak-256)   │
                                    └────────┬────────┘
                                             │
                                    ┌────────▼────────┐
                                    │   SQLite DB     │
                                    │  (Hashes/Logs)  │
                                    └─────────────────┘
```

## Project Structure

```
HushHash/
├── backend/                  # FastAPI backend server
│   ├── main.py              # FastAPI application & API endpoints
│   ├── crypto_core.py       # SHA-3 cryptographic implementation
│   ├── database.py          # Database operations
│   ├── models.py            # SQLAlchemy database models
│   ├── security_evaluation.py # Security testing module
│   └── requirements.txt     # Python dependencies
├── frontend/                 # Streamlit frontend dashboard
│   ├── app.py               # Streamlit application
│   └── requirements.txt     # Python dependencies
├── docs/                     # Documentation
│   ├── Threat_Model.md      # Threat analysis
│   ├── System_Architecture.md # Architecture documentation
│   └── Security_Evaluation.md # Security test results
├── data/                     # Sample test files
│   ├── Confidential.txt     # Sample confidential document
│   └── Public.txt           # Sample public document
└── README.md                # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Virtual Environment Setup
Before installing the dependencies, it's recommended to create a virtual environment to isolate the project dependencies.

```bash
python -m venv venv
```
Activate the virtual environment:

```bash
.\venv\Scripts\activate
```

### Backend Setup
1. Navigate to the backend directory:
```bash
cd backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start the backend server:
```bash
python main.py
```

The backend will start on `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start the Streamlit dashboard:
```bash
streamlit run app.py
```

The frontend will open in your browser at `http://localhost:8501`

## Usage

### 1. Add Confidential Documents

1. Navigate to the **Confidential Database** page in the dashboard
2. Upload a confidential file (e.g., `../data/Confidential.txt`)
3. Add description and category (optional)
4. Click **Add to Database**

The system will compute the SHA-3 hash and store it in the confidential database.

### 2. Scan Files

1. Navigate to the **File Scanner** page
2. Upload a file to scan
3. Enter User ID (optional)
4. Click **Scan File**

The system will:
- Compute the SHA-3 hash of the uploaded file
- Compare it against the confidential database
- Block or allow the file based on the match
- Log the scan operation

### 3. View Security Logs

1. Navigate to the **Security Logs** page
2. View recent scan activity
3. Review security events and violations
4. Monitor DLP effectiveness

### 4. Generate Hashes

1. Navigate to the **Hash Generator** page
2. Enter text or upload a file
3. Click **Generate Hash**
4. View the SHA-3 hash value

## API Endpoints

### Hash Operations
- `POST /hash/file` - Hash an uploaded file
- `POST /hash/text` - Hash text content

### Scan Operations
- `POST /scan/file` - Scan a file against confidential database

### Confidential Database
- `POST /confidential/add` - Add confidential hash to database
- `GET /confidential/list` - List all confidential hashes
- `DELETE /confidential/{id}` - Remove a confidential hash

### Logging
- `GET /logs/scans` - Get recent scan logs
- `GET /logs/security` - Get security events

### System
- `GET /health` - Health check endpoint
- `GET /` - API information

## Security Evaluation

Run the security evaluation module to test the cryptographic implementation:

```bash
cd backend
python security_evaluation.py
```

This will run tests for:
- Hash collision resistance
- Preimage resistance
- Constant-time comparison
- Key generation strength
- Avalanche effect
- File hashing consistency
- Large file handling

## Cryptographic Core

### SHA-3 Implementation
The system uses Python's `hashlib` module which implements the SHA-3 (Keccak) standard as specified in FIPS 202.

**Algorithm**: SHA-3-256 (Keccak)
**Output Size**: 256 bits (64 hex characters)
**Security Properties**:
- Collision resistance: 2¹²⁸
- Preimage resistance: 2²⁵⁶
- Second preimage resistance: 2²⁵⁶

### Key Management
- **Salt Generation**: Cryptographically secure random salts (32 bytes)
- **Master Key**: 256-bit key for enhanced security
- **Key Derivation**: PBKDF2-HMAC-SHA256 with 100,000 iterations

### Security Features
- Constant-time hash comparison to prevent timing attacks
- Secure random number generation using `secrets` module
- Chunked file reading for memory efficiency
- Comprehensive audit logging

## Threat Model

### Primary Threats
1. **Malicious Insider**: Employees attempting to exfiltrate data
2. **External Attacker**: Unauthorized access to system or data
3. **Accidental Leak**: Unintentional disclosure by authorized users

### Mitigation Strategies
- SHA-3 collision resistance prevents hash spoofing
- Constant-time comparison prevents timing attacks
- Comprehensive logging for audit trails
- Database encryption (recommended for production)
- TLS encryption for communications (recommended)

See `docs/Threat_Model.md` for detailed threat analysis.

## Performance

### Hash Computation
- Small files (< 1MB): < 20ms
- Medium files (1-10MB): 20-250ms
- Large files (> 10MB): ~40MB/s throughput

### Database Operations
- Hash lookup: < 1ms (indexed)
- Insert operation: ~2ms
- Log retrieval: ~3ms

## Limitations

1. **Exact Match Only**: System detects only exact hash matches
2. **No Content Analysis**: Slightly modified files may bypass detection
3. **No Authentication**: Current version lacks user authentication (recommended for production)
4. **HTTP Communication**: Unencrypted by default (TLS recommended for production)

## Future Enhancements

1. **Authentication**: JWT-based authentication with role-based access control
2. **TLS/HTTPS**: Encrypted communications
3. **Content Analysis**: NLP-based detection of sensitive content
4. **Fuzzy Hashing**: Detection of similar but not identical files
5. **Machine Learning**: Anomaly detection for behavioral analysis
6. **Email Integration**: Direct email scanning integration
7. **Cloud Monitoring**: Real-time cloud upload monitoring

## Security Recommendations

### Critical (Implement Before Production)
1. Enable TLS/HTTPS for all communications
2. Implement authentication and authorization
3. Encrypt database at rest
4. Add rate limiting to prevent DoS attacks

### High Priority
5. Implement comprehensive input validation
6. Add real-time monitoring and alerting
7. Regular security audits and penetration testing

## Compliance

The system complies with:
- **NIST FIPS 202**: SHA-3 Standard
- **ISO/IEC 10118-3**: SHA-3 Specification
- **RFC 7694**: SHA-3 and SHAKE

## Team

This project was developed for the Cryptographic Systems Design and Implementation course.

## License

Educational use only.

## Acknowledgments

- SHA-3 (Keccak) algorithm by Guido Bertoni, Joan Daemen, Michaël Peeters, and Gilles Van Assche
- FastAPI framework by Sebastián Ramírez
- Streamlit by Streamlit Inc.
- Python hashlib module cryptographic implementations
