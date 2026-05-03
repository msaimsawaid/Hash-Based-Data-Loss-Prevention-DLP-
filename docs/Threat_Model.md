# Threat Model - Hash-Based DLP System

## System Overview
The Hash-Based Data Loss Prevention (DLP) system uses SHA-3 cryptographic hashing to detect and prevent the unauthorized transmission of confidential documents. The system consists of:
- **Backend API**: FastAPI server handling cryptographic operations
- **Frontend Dashboard**: Streamlit interface for users
- **Database**: SQLite database storing confidential hashes and logs
- **Cryptographic Core**: SHA-3 (Keccak) hashing implementation

## Threat Actors

### 1. Malicious Insider (Primary Threat)
**Description**: Employees or contractors with legitimate access to confidential documents who attempt to exfiltrate data.

**Capabilities**:
- Access to confidential documents
- Ability to upload files to external services
- Knowledge of internal systems
- Potential administrative access

**Goals**:
- Exfiltrate confidential documents
- Bypass DLP controls
- Cover tracks of data theft

### 2. External Attacker
**Description**: External threat actors attempting to gain unauthorized access to the system or data.

**Capabilities**:
- Network access to the system
- Ability to exploit vulnerabilities
- Limited knowledge of internal systems

**Goals**:
- Access confidential hash database
- Manipulate DLP rules
- Steal sensitive information

### 3. Accidental Data Leak
**Description**: Unintentional disclosure of confidential information by authorized users.

**Capabilities**:
- Legitimate access to documents
- No malicious intent
- May not understand data classification

**Goals**:
- None (accidental)

## Assets

### Critical Assets
1. **Confidential Hash Database**: Contains SHA-3 hashes of sensitive documents
2. **Scan Logs**: Records of all file scans and violations
3. **Security Events**: Detailed security incident logs
4. **Cryptographic Keys**: Master keys and salts for hash operations

### Secondary Assets
1. **Source Code**: Implementation details of DLP system
2. **Configuration Files**: System settings and parameters
3. **User Data**: User identifiers and access patterns

## Threat Scenarios

### Scenario 1: Hash Collision Attack
**Threat**: Attacker attempts to create a file with the same SHA-3 hash as a confidential document.

**Likelihood**: Very Low
- SHA-3 is cryptographically secure
- Collision resistance is a core property
- 256-bit hash provides 2^256 search space

**Impact**: High
- Could bypass DLP detection
- Allow exfiltration of modified confidential data

**Mitigation**:
- Use SHA-3-256 (cryptographically secure)
- Implement file size verification
- Add content analysis as secondary check
- Regular hash algorithm review

### Scenario 2: Database Tampering
**Threat**: Attacker modifies the confidential hash database to remove entries.

**Likelihood**: Medium
- Database stored locally
- Potential SQL injection vulnerabilities
- Insider threat with database access

**Impact**: High
- DLP system would fail to block confidential files
- System integrity compromised

**Mitigation**:
- Database encryption at rest
- Role-based access control
- Audit logging for all database modifications
- Regular integrity checks
- Database backups with versioning

### Scenario 3: Replay Attack
**Threat**: Attacker replays a previously scanned file hash to bypass detection.

**Likelihood**: Low
- System logs all scans
- Timestamp verification
- User tracking

**Impact**: Medium
- Could allow repeated exfiltration attempts

**Mitigation**:
- Timestamp-based validation
- User-specific scan quotas
- Rate limiting
- Anomaly detection on scan patterns

### Scenario 4: Dictionary Attack on Hashes
**Threat**: Attacker attempts to reverse-engineer confidential data from hash values.

**Likelihood**: Very Low
- SHA-3 is preimage-resistant
- No known practical attacks
- Large search space

**Impact**: Medium
- Could reveal document content
- Privacy violation

**Mitigation**:
- Use strong SHA-3 variant (256-bit or higher)
- Salt hashes for additional security
- Limit hash database access
- Implement hash obfuscation in logs

### Scenario 5: Man-in-the-Middle Attack
**Threat**: Attacker intercepts communication between frontend and backend.

**Likelihood**: Medium
- HTTP communication (if not secured)
- Network-level attacks possible

**Impact**: Medium
- Could modify scan results
- Intercept file contents
- Inject malicious data

**Mitigation**:
- Enforce HTTPS/TLS for all communications
- Certificate validation
- API authentication
- Request signing

### Scenario 6: Denial of Service
**Threat**: Attacker overwhelms the system with scan requests.

**Likelihood**: Medium
- No rate limiting initially
- Resource-intensive hashing operations

**Impact**: Medium
- System becomes unavailable
- Legitimate scans blocked

**Mitigation**:
- Implement rate limiting
- Request queuing
- Resource quotas per user
- Caching of hash results

## Attack Surface Analysis

### Network Layer
- **Exposed Services**: FastAPI backend (port 8000), Streamlit frontend (port 8501)
- **Attack Vectors**: Port scanning, network injection, MITM
- **Controls**: Firewall rules, TLS encryption, network segmentation

### Application Layer
- **API Endpoints**: 10 REST endpoints for file operations
- **Attack Vectors**: SQL injection, file upload vulnerabilities, authentication bypass
- **Controls**: Input validation, parameterized queries, file type restrictions

### Cryptographic Layer
- **Hashing Algorithm**: SHA-3-256
- **Attack Vectors**: Collision attacks, preimage attacks, side-channel attacks
- **Controls**: Standard library implementation, constant-time comparison, regular algorithm review

### Data Layer
- **Database**: SQLite file-based database
- **Attack Vectors**: File system access, direct database manipulation
- **Controls**: File permissions, database encryption, access logging

## Security Controls

### Preventive Controls
1. **Cryptographic**: SHA-3-256 hashing, constant-time comparison
2. **Access Control**: Role-based access, authentication requirements
3. **Input Validation**: File type restrictions, size limits, content sanitization
4. **Network Security**: TLS encryption, firewall rules

### Detective Controls
1. **Logging**: Comprehensive audit logs for all operations
2. **Monitoring**: Real-time dashboards, alerting on violations
3. **Integrity Checks**: Database verification, hash validation
4. **Anomaly Detection**: Pattern analysis on scan behavior

### Corrective Controls
1. **Incident Response**: Automated blocking, security event logging
2. **Backup/Restore**: Database backups, version control
3. **System Recovery**: Graceful degradation, failover mechanisms
4. **Post-Incident Analysis**: Forensic capabilities, root cause analysis

## Assumptions
1. SHA-3 remains cryptographically secure against practical attacks
2. Database access is properly restricted to authorized personnel
3. Network communications can be secured with TLS
4. Users have legitimate need to access and scan files
5. System administrators follow security best practices

## Limitations
1. Hash-based detection cannot identify modified versions of confidential files
2. System relies on accurate classification of confidential documents
3. No content analysis for detecting similar but not identical content
4. Database size grows linearly with number of confidential documents
5. Single point of failure if database is compromised

## Recommendations
1. Implement multi-factor authentication for administrative access
2. Add content-based analysis as secondary detection layer
3. Deploy database encryption at rest
4. Implement automated security testing
5. Regular penetration testing
6. Security awareness training for users
7. Incident response procedures
8. Regular security audits
