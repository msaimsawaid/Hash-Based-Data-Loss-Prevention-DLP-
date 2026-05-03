# System Architecture - Hash-Based DLP System

## Overview
The Hash-Based Data Loss Prevention (DLP) system is designed to detect and prevent unauthorized transmission of confidential documents using SHA-3 cryptographic hashing. The system follows a modular three-tier architecture with clear separation of concerns.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Browser    │  │   Browser    │  │   Browser    │          │
│  │  (Admin)     │  │  (Employee)  │  │  (Auditor)   │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
└─────────┼─────────────────┼─────────────────┼──────────────────┘
          │                 │                 │
          └─────────────────┼─────────────────┘
                           │
                    ┌──────▼──────┐
                    │  HTTPS/TLS  │
                    └──────┬──────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                      Presentation Layer                         │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              Streamlit Frontend Dashboard               │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐ │    │
│  │  │ Dashboard│  │ Scanner  │  │ Hash Gen │  │  Logs  │ │    │
│  │  └──────────┘  └──────────┘  └──────────┘  └────────┘ │    │
│  └────────────────────────┬────────────────────────────────┘    │
└───────────────────────────┼────────────────────────────────────┘
                            │
                    ┌───────▼────────┐
                    │   REST API     │
                    │  (FastAPI)     │
                    └───────┬────────┘
                            │
┌───────────────────────────▼────────────────────────────────────┐
│                      Application Layer                         │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              FastAPI Backend Server                      │    │
│  │  ┌─────────────────────────────────────────────────┐   │    │
│  │  │           API Endpoints & Controllers            │   │    │
│  │  │  - /hash/file    - /hash/text                    │   │    │
│  │  │  - /scan/file    - /confidential/*               │   │    │
│  │  │  - /logs/*       - /health                       │   │    │
│  │  └────────────────────────┬────────────────────────┘   │    │
│  │                           │                             │    │
│  │  ┌────────────────────────▼────────────────────────┐   │    │
│  │  │              Business Logic                     │   │    │
│  │  │  - File processing & validation                 │   │    │
│  │  │  - Hash computation & comparison                │   │    │
│  │  │  - Security event generation                    │   │    │
│  │  └────────────────────────┬────────────────────────┘   │    │
│  │                           │                             │    │
│  │  ┌────────────────────────▼────────────────────────┐   │    │
│  │  │         Cryptographic Core (SHA-3)               │   │    │
│  │  │  - SHA-3 hashing (Keccak)                       │   │    │
│  │  │  - Key management & derivation                  │   │    │
│  │  │  - Constant-time comparison                     │   │    │
│  │  └────────────────────────┬────────────────────────┘   │    │
│  └───────────────────────────┼────────────────────────────┘    │
└──────────────────────────────┼─────────────────────────────────┘
                               │
┌──────────────────────────────▼─────────────────────────────────┐
│                        Data Layer                              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Database (SQLite)                          │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │   │
│  │  │ Confidential │  │   Scan Logs  │  │   Security   │ │   │
│  │  │    Hashes    │  │              │  │   Events     │ │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              File Storage (Temporary)                   │   │
│  │  - Uploaded files for hashing                           │   │
│  │  - Auto-cleanup after processing                        │   │
│  └─────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```

## Component Descriptions

### 1. Presentation Layer (Frontend)
**Technology**: Streamlit (Python)

**Components**:
- **Dashboard**: Overview of system status, statistics, and recent events
- **File Scanner**: Interface for uploading and scanning files
- **Hash Generator**: Tool for computing SHA-3 hashes of files/text
- **Confidential Database**: Management interface for confidential hash registry
- **Security Logs**: View scan logs and security events
- **System Status**: Health monitoring and system information

**Responsibilities**:
- User interface rendering
- User input validation
- API communication
- Data visualization
- Error handling and user feedback

### 2. Application Layer (Backend)
**Technology**: FastAPI (Python)

**Components**:

#### API Controllers
- **Hash Controller**: Handles file and text hashing operations
- **Scan Controller**: Manages file scanning against confidential database
- **Confidential Controller**: CRUD operations for confidential hash database
- **Logs Controller**: Manages scan logs and security events
- **Health Controller**: System health monitoring

#### Business Logic
- **File Processing**: File upload handling, temporary storage, cleanup
- **Hash Validation**: Hash comparison and matching logic
- **Security Logic**: Violation detection, event generation
- **Audit Logic**: Comprehensive logging of all operations

#### Cryptographic Core
- **SHA-3 Implementation**: Uses Python's hashlib SHA-3 (Keccak)
- **Key Management**: Salt generation, key derivation using PBKDF2
- **Secure Comparison**: Constant-time hash comparison to prevent timing attacks

**Responsibilities**:
- Request processing and routing
- Cryptographic operations
- Business rule enforcement
- Security policy implementation
- API response generation

### 3. Data Layer
**Technology**: SQLAlchemy ORM with SQLite

**Database Schema**:

#### Confidential Hashes Table
```sql
- id: INTEGER (Primary Key)
- filename: VARCHAR(255)
- hash_value: VARCHAR(128) (Indexed, Unique)
- algorithm: VARCHAR(50)
- file_size: INTEGER
- uploaded_at: DATETIME
- description: TEXT
- category: VARCHAR(100)
- is_active: BOOLEAN
```

#### Scan Logs Table
```sql
- id: INTEGER (Primary Key)
- filename: VARCHAR(255)
- hash_value: VARCHAR(128)
- is_confidential: BOOLEAN
- scan_timestamp: DATETIME
- user_id: VARCHAR(100)
- action_taken: VARCHAR(100)
- matched_against: VARCHAR(255)
```

#### Security Events Table
```sql
- id: INTEGER (Primary Key)
- event_type: VARCHAR(50)
- severity: VARCHAR(20)
- description: TEXT
- filename: VARCHAR(255)
- hash_value: VARCHAR(128)
- user_id: VARCHAR(100)
- ip_address: VARCHAR(45)
- timestamp: DATETIME
- resolved: BOOLEAN
```

**Responsibilities**:
- Data persistence
- Query optimization
- Transaction management
- Data integrity enforcement

## Data Flow

### File Upload and Scan Flow
```
1. User uploads file via Streamlit frontend
2. Frontend sends POST request to /scan/file endpoint
3. Backend validates file type and size
4. Backend saves file to temporary storage
5. Cryptographic core computes SHA-3 hash
6. Database manager queries confidential hash database
7. Hash comparison performed (constant-time)
8. If match found:
   - Security event logged
   - Action marked as BLOCKED
   - Alert generated
9. If no match:
   - Action marked as ALLOWED
   - Scan logged for audit
10. Temporary file deleted
11. Response sent to frontend
12. Frontend displays results to user
```

### Confidential Hash Registration Flow
```
1. Admin uploads confidential file via frontend
2. Frontend sends POST request to /confidential/add endpoint
3. Backend validates file
4. Cryptographic core computes SHA-3 hash
5. Database manager checks for existing hash
6. If new hash:
   - Added to confidential database
   - Metadata recorded (filename, size, category, description)
7. Response sent to frontend
8. Frontend confirms registration
```

### Security Event Monitoring Flow
```
1. DLP violation detected during scan
2. Security event logged to database
3. Frontend dashboard polls /logs/security endpoint
4. Recent events retrieved and displayed
5. High-severity events highlighted
6. Admin can review and mark as resolved
```

## Security Architecture

### Authentication & Authorization
- **Current**: Basic user ID tracking (no authentication)
- **Recommended**: JWT-based authentication with role-based access control
- **Roles**: Admin (full access), User (scan only), Auditor (read-only)

### Communication Security
- **Current**: HTTP (unencrypted)
- **Recommended**: HTTPS/TLS 1.3 for all communications
- **Additional**: API key authentication, request signing

### Data Security
- **In Transit**: TLS encryption (recommended)
- **At Rest**: Database encryption (recommended)
- **In Memory**: Secure memory handling for sensitive operations

### Audit Trail
- All file scans logged with timestamp, user, and result
- All database modifications logged
- Security events with severity levels
- Immutable log storage (recommended)

## Performance Considerations

### Scalability
- **Current**: Single-server deployment
- **Bottlenecks**: File I/O, hash computation, database queries
- **Scaling Strategy**:
  - Horizontal scaling with load balancer
  - Database migration to PostgreSQL/MySQL
  - Caching layer (Redis) for frequently accessed hashes
  - Asynchronous processing for large files

### Optimization
- **Hash Computation**: Chunked file reading (8KB chunks)
- **Database**: Indexed hash values for fast lookup
- **Caching**: Hash result caching for duplicate scans
- **Rate Limiting**: Prevent abuse and resource exhaustion

## Deployment Architecture

### Development Environment
```
┌─────────────────────────────────┐
│  Development Machine            │
│  - Backend: localhost:8000      │
│  - Frontend: localhost:8501     │
│  - Database: SQLite file        │
└─────────────────────────────────┘
```

### Production Environment (Recommended)
```
┌─────────────────────────────────────────────────────────┐
│                    Load Balancer                        │
│                    (Nginx/HAProxy)                      │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
┌───────▼──────┐ ┌──▼──────┐ ┌───▼─────────┐
│  Backend 1   │ │Backend 2│ │  Backend N  │
│  (FastAPI)   │ │(FastAPI)│ │  (FastAPI)  │
└───────┬──────┘ └──┬──────┘ └───┬─────────┘
        │            │            │
        └────────────┼────────────┘
                     │
        ┌────────────▼────────────┐
        │   PostgreSQL Database   │
        │   (with replication)    │
        └─────────────────────────┘
```

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Streamlit | User interface and dashboard |
| Backend | FastAPI | REST API and business logic |
| Cryptography | hashlib (SHA-3) | Secure hashing operations |
| Database | SQLite (via SQLAlchemy) | Data persistence |
| HTTP Server | Uvicorn | ASGI server for FastAPI |
| Data Validation | Pydantic | Input validation and serialization |
| Visualization | Plotly | Charts and graphs in dashboard |

## Future Enhancements

1. **Machine Learning**: Content-based detection using ML models
2. **Multi-Algorithm Support**: Support for multiple hash algorithms
3. **Real-time Monitoring**: WebSocket-based live updates
4. **Advanced Analytics**: Behavioral analysis and anomaly detection
5. **Integration**: Email scanning, cloud storage monitoring
6. **Mobile App**: Mobile interface for on-the-go monitoring
7. **API Rate Limiting**: Enhanced protection against abuse
8. **Distributed Tracing**: Improved observability and debugging
