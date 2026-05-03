# API Documentation - Hash-Based DLP System

## Base URL
```
http://localhost:8000
```

## Authentication
Current version does not require authentication. **Recommended for production**: Implement JWT-based authentication.

## Content Type
All requests use `multipart/form-data` for file uploads and `application/json` for responses.

---

## Endpoints

### 1. Root Endpoint
**GET** `/`

Returns API information and status.

**Response**:
```json
{
  "message": "Hash-Based DLP System API",
  "version": "1.0.0",
  "status": "operational"
}
```

---

### 2. Hash File
**POST** `/hash/file`

Computes SHA-3 hash of an uploaded file.

**Request**:
- `file` (required): File to hash

**Response**:
```json
{
  "algorithm": "sha3_256",
  "hash_value": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
  "input_length": 1024,
  "timestamp": "2026-04-27 20:32:00"
}
```

**Example**:
```bash
curl -X POST "http://localhost:8000/hash/file" \
  -F "file=@/path/to/file.txt"
```

---

### 3. Hash Text
**POST** `/hash/text`

Computes SHA-3 hash of text content.

**Request**:
- `text` (required): Text string to hash

**Response**:
```json
{
  "algorithm": "sha3_256",
  "hash_value": "3a7bd3e2360a44d69ec2f2e4e7b5a5f8f1d2c3b4a5d6e7f8a9b0c1d2e3f4a5b6",
  "input_length": 25,
  "timestamp": "2026-04-27 20:32:00"
}
```

**Example**:
```bash
curl -X POST "http://localhost:8000/hash/text" \
  -F "text=Hello World"
```

---

### 4. Scan File
**POST** `/scan/file`

Scans a file against the confidential hash database.

**Request**:
- `file` (required): File to scan
- `user_id` (optional): User identifier for logging

**Response**:
```json
{
  "filename": "document.pdf",
  "hash_value": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
  "is_confidential": true,
  "matched_against": "Confidential.txt",
  "action_taken": "BLOCKED",
  "timestamp": "2026-04-27 20:32:00"
}
```

**Example**:
```bash
curl -X POST "http://localhost:8000/scan/file" \
  -F "file=@/path/to/document.pdf" \
  -F "user_id=john.doe"
```

---

### 5. Add Confidential Hash
**POST** `/confidential/add`

Adds a file's hash to the confidential database.

**Request**:
- `file` (required): Confidential file to register
- `description` (optional): Description of the file
- `category` (optional): Category (e.g., Financial, HR, Legal)

**Response**:
```json
{
  "message": "Confidential hash added successfully",
  "id": 1,
  "filename": "Confidential.txt",
  "hash_value": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a"
}
```

**Example**:
```bash
curl -X POST "http://localhost:8000/confidential/add" \
  -F "file=@/path/to/confidential.txt" \
  -F "description=Financial projections Q3 2026" \
  -F "category=Financial"
```

---

### 6. List Confidential Hashes
**GET** `/confidential/list`

Retrieves all active confidential hashes in the database.

**Response**:
```json
{
  "count": 2,
  "hashes": [
    {
      "id": 1,
      "filename": "Confidential.txt",
      "hash_value": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
      "algorithm": "sha3_256",
      "file_size": 1024,
      "category": "Financial",
      "uploaded_at": "2026-04-27 20:30:00"
    },
    {
      "id": 2,
      "filename": "HR_Records.pdf",
      "hash_value": "b8ffd7g9cg2fe87762d25867b172e773g691ge5ef54c5agb93e91b5c91g9545b",
      "algorithm": "sha3_256",
      "file_size": 2048,
      "category": "HR",
      "uploaded_at": "2026-04-27 20:31:00"
    }
  ]
}
```

**Example**:
```bash
curl -X GET "http://localhost:8000/confidential/list"
```

---

### 7. Delete Confidential Hash
**DELETE** `/confidential/{hash_id}`

Deactivates a confidential hash by ID.

**Parameters**:
- `hash_id` (path parameter): ID of the hash to deactivate

**Response**:
```json
{
  "message": "Hash 1 deactivated successfully"
}
```

**Example**:
```bash
curl -X DELETE "http://localhost:8000/confidential/1"
```

---

### 8. Get Scan Logs
**GET** `/logs/scans`

Retrieves recent scan logs.

**Query Parameters**:
- `limit` (optional): Number of logs to return (default: 100)

**Response**:
```json
{
  "count": 3,
  "logs": [
    {
      "id": 1,
      "filename": "document.pdf",
      "hash_value": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
      "is_confidential": true,
      "action_taken": "BLOCKED",
      "user_id": "john.doe",
      "timestamp": "2026-04-27 20:32:00"
    },
    {
      "id": 2,
      "filename": "public.txt",
      "hash_value": "c8ffe9a587b126f152ed32189e1b682c3889a4e3f4a5b6c7d8e9f0a1b2c3d4e5",
      "is_confidential": false,
      "action_taken": "ALLOWED",
      "user_id": "jane.smith",
      "timestamp": "2026-04-27 20:33:00"
    }
  ]
}
```

**Example**:
```bash
curl -X GET "http://localhost:8000/logs/scans?limit=50"
```

---

### 9. Get Security Events
**GET** `/logs/security`

Retrieves recent security events.

**Query Parameters**:
- `limit` (optional): Number of events to return (default: 100)

**Response**:
```json
[
  {
    "id": 1,
    "event_type": "DLP_VIOLATION",
    "severity": "HIGH",
    "description": "Confidential data detected: document.pdf",
    "filename": "document.pdf",
    "timestamp": "2026-04-27 20:32:00",
    "resolved": false
  },
  {
    "id": 2,
    "event_type": "SYSTEM_START",
    "severity": "INFO",
    "description": "DLP system started",
    "filename": null,
    "timestamp": "2026-04-27 20:00:00",
    "resolved": true
  }
]
```

**Example**:
```bash
curl -X GET "http://localhost:8000/logs/security?limit=20"
```

---

### 10. Health Check
**GET** `/health`

Returns system health status.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2026-04-27 20:32:00",
  "database": "connected"
}
```

**Example**:
```bash
curl -X GET "http://localhost:8000/health"
```

---

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "detail": "Error message description"
}
```

### Common HTTP Status Codes

- `200 OK`: Request successful
- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

### Error Examples

**File Not Found**:
```json
{
  "detail": "Hash not found"
}
```

**Validation Error**:
```json
{
  "detail": [
    {
      "loc": ["body", "file"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## Rate Limiting

Current version does not implement rate limiting. **Recommended for production**: Implement rate limiting to prevent abuse.

**Recommended Limits**:
- 100 requests per minute per user
- 1000 requests per minute per IP

---

## Security Considerations

### Current Security
- SHA-3 cryptographic hashing
- Constant-time hash comparison
- Comprehensive audit logging
- Input validation

### Recommended Enhancements
1. **Authentication**: Implement JWT-based authentication
2. **TLS/HTTPS**: Enable encrypted communications
3. **API Keys**: Require API keys for external access
4. **Request Signing**: Sign requests for integrity
5. **IP Whitelisting**: Restrict access to trusted IPs

---

## Integration Examples

### Python Example

```python
import requests

# Scan a file
def scan_file(file_path, user_id=None):
    url = "http://localhost:8000/scan/file"
    files = {"file": open(file_path, "rb")}
    data = {"user_id": user_id} if user_id else {}
    
    response = requests.post(url, files=files, data=data)
    return response.json()

# Add confidential file
def add_confidential(file_path, description=None, category=None):
    url = "http://localhost:8000/confidential/add"
    files = {"file": open(file_path, "rb")}
    data = {}
    if description:
        data["description"] = description
    if category:
        data["category"] = category
    
    response = requests.post(url, files=files, data=data)
    return response.json()

# Usage
result = scan_file("document.pdf", user_id="john.doe")
if result["is_confidential"]:
    print(f"BLOCKED: Matches {result['matched_against']}")
else:
    print("ALLOWED: No confidential content detected")
```

### JavaScript Example

```javascript
// Scan a file
async function scanFile(file, userId = null) {
    const formData = new FormData();
    formData.append('file', file);
    if (userId) formData.append('user_id', userId);
    
    const response = await fetch('http://localhost:8000/scan/file', {
        method: 'POST',
        body: formData
    });
    
    return await response.json();
}

// Usage
const fileInput = document.getElementById('fileInput');
fileInput.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    const result = await scanFile(file, 'john.doe');
    
    if (result.is_confidential) {
        alert(`BLOCKED: Matches ${result.matched_against}`);
    } else {
        alert('ALLOWED: No confidential content detected');
    }
});
```

---

## Interactive API Documentation

When the backend is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

These provide interactive API documentation with the ability to test endpoints directly.
