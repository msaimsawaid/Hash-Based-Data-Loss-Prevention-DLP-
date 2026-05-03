# User Guide - Hash-Based DLP System

## Table of Contents
1. [Getting Started](#getting-started)
2. [Dashboard Overview](#dashboard-overview)
3. [Adding Confidential Documents](#adding-confidential-documents)
4. [Scanning Files](#scanning-files)
5. [Generating Hashes](#generating-hashes)
6. [Managing Confidential Database](#managing-confidential-database)
7. [Viewing Security Logs](#viewing-security-logs)
8. [System Monitoring](#system-monitoring)
9. [Troubleshooting](#troubleshooting)

---

## Getting Started

### Prerequisites
- Backend server running on `http://localhost:8000`
- Python 3.8+ installed
- Modern web browser (Chrome, Firefox, Edge, Safari)

### Launching the Application

1. **Start the Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   python main.py
   ```

2. **Start the Frontend** (in a new terminal):
   ```bash
   cd frontend
   pip install -r requirements.txt
   streamlit run app.py
   ```

3. **Open the Dashboard**:
   - The Streamlit dashboard will open automatically in your browser
   - Alternatively, navigate to `http://localhost:8501`

### Initial Setup

Before using the DLP system for scanning, you need to:
1. Add confidential documents to the database (see [Adding Confidential Documents](#adding-confidential-documents))
2. Verify system status (see [System Monitoring](#system-monitoring))

---

## Dashboard Overview

The dashboard consists of six main pages accessible via the sidebar:

1. **Dashboard**: Overview of system status, statistics, and recent events
2. **File Scanner**: Upload and scan files for confidential content
3. **Hash Generator**: Compute SHA-3 hashes of files or text
4. **Confidential Database**: Manage the registry of protected documents
5. **Security Logs**: View scan logs and security events
6. **System Status**: Health monitoring and system information

### Navigation
- Use the sidebar on the left to navigate between pages
- Each page provides specific functionality for DLP operations

---

## Adding Confidential Documents

### Purpose
Register confidential documents in the DLP system so they can be detected during scans.

### Steps

1. **Navigate to Confidential Database**:
   - Click "Confidential Database" in the sidebar
   - Select the "Add Confidential File" tab

2. **Upload the File**:
   - Click "Browse files" or drag and drop
   - Select the confidential document (supports: txt, pdf, doc, docx, png, jpg, jpeg)

3. **Add Metadata** (Optional):
   - **Description**: Describe the confidential content
     - Example: "Q3 2026 Financial Projections"
   - **Category**: Classify the document type
     - Examples: Financial, HR, Legal, Technical, Strategic

4. **Add to Database**:
   - Click the "➕ Add to Database" button
   - Wait for processing confirmation
   - The file's SHA-3 hash will be computed and stored

5. **Confirmation**:
   - A success message will appear
   - The document details will be displayed
   - Switch to the "View Database" tab to verify

### Best Practices
- Add all documents that contain sensitive information
- Use descriptive categories for better organization
- Keep descriptions clear and specific
- Regularly update the database with new confidential documents

### What Happens
- The file is temporarily stored
- SHA-3 hash is computed using the Keccak algorithm
- Hash and metadata are stored in the database
- Temporary file is deleted
- Document is now protected by the DLP system

---

## Scanning Files

### Purpose
Check if a file contains confidential data by comparing its hash against the confidential database.

### Steps

1. **Navigate to File Scanner**:
   - Click "File Scanner" in the sidebar

2. **Upload the File**:
   - Click "Browse files" or drag and drop
   - Select the file to scan (supports: txt, pdf, doc, docx, png, jpg, jpeg)

3. **Enter User ID** (Optional):
   - Provide a user identifier for audit purposes
   - Example: "john.doe" or employee ID

4. **Scan the File**:
   - Click the "🔍 Scan File" button
   - Wait for the scan to complete

5. **Review Results**:
   - **Green Box (✅)**: File is safe - no confidential content detected
   - **Red Box (⚠️)**: Confidential data detected - file blocked
   - View technical details by expanding "Technical Details"

### Understanding Results

**Allowed File**:
```
✅ File is Safe
No confidential content detected.
Action: ALLOWED
```

**Blocked File**:
```
⚠️ CONFIDENTIAL DATA DETECTED!
This file matches a confidential document in the database.
Matched Against: Confidential.txt
Action: BLOCKED
```

### Technical Details
Expand the "Technical Details" section to view:
- Filename
- SHA-3 Hash value
- Scan timestamp
- User ID (if provided)

### What Happens During Scanning
1. File is temporarily uploaded
2. SHA-3 hash is computed
3. Hash is compared against confidential database
4. If match found: Security event logged, file blocked
5. If no match: Scan logged, file allowed
6. Temporary file is deleted
7. Results are displayed

### Use Cases
- **Email Attachments**: Scan before sending via email
- **Cloud Uploads**: Scan before uploading to cloud storage
- **File Transfers**: Scan before transferring to external systems
- **Download Verification**: Verify downloaded files are not confidential

---

## Generating Hashes

### Purpose
Compute SHA-3 hashes of files or text for verification or documentation purposes.

### Steps

#### Hash Text

1. **Navigate to Hash Generator**:
   - Click "Hash Generator" in the sidebar

2. **Select Input Type**:
   - Choose "Text" radio button

3. **Enter Text**:
   - Type or paste text into the text area
   - Example: "This is sensitive information"

4. **Generate Hash**:
   - Click "Generate Hash" button
   - SHA-3 hash will be displayed

5. **View Results**:
   - Hash value in code block
   - Full JSON response with metadata

#### Hash File

1. **Select Input Type**:
   - Choose "File" radio button

2. **Upload File**:
   - Click "Browse files" or drag and drop
   - Select the file to hash

3. **Generate Hash**:
   - Click "Generate Hash" button
   - Wait for processing

4. **View Results**:
   - Hash value in code block
   - Full JSON response with metadata

### Output Format
```json
{
  "algorithm": "sha3_256",
  "hash_value": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
  "input_length": 1024,
  "timestamp": "2026-04-27 20:32:00"
}
```

### Use Cases
- **Document Verification**: Verify document integrity
- **Hash Comparison**: Compare hashes manually
- **Audit Documentation**: Record hash values for compliance
- **Security Research**: Study hash properties

---

## Managing Confidential Database

### Purpose
View, manage, and remove confidential document hashes from the database.

### Viewing the Database

1. **Navigate to Confidential Database**
2. **Select "View Database" tab**
3. **View all registered confidential files**:
   - ID
   - Filename
   - Hash value (truncated)
   - Algorithm
   - File size
   - Category
   - Upload date

### Removing a Confidential Hash

1. **Scroll to "Remove Confidential File" section**
2. **Enter the Hash ID**:
   - Find the ID from the database table
   - Enter the numeric ID (e.g., 1, 2, 3)
3. **Click "🗑️ Remove Hash"**
4. **Confirmation**:
   - Success message appears
   - Hash is deactivated (not deleted for audit purposes)
   - File will no longer be detected as confidential

### Best Practices
- Regularly review the database
- Remove hashes for documents that are no longer confidential
- Keep the database organized with proper categories
- Document reasons for hash removal for audit purposes

### Database Statistics
The dashboard shows:
- Total number of confidential files
- Distribution by category
- Most recent additions

---

## Viewing Security Logs

### Purpose
Monitor DLP system activity, review scan history, and track security events.

### Scan Logs

1. **Navigate to Security Logs**
2. **Select "Scan Logs" tab**
3. **View recent scan activity**:
   - ID
   - Filename
   - Hash value
   - Status (🔴 BLOCKED / 🟢 ALLOWED)
   - Action taken
   - User ID
   - Timestamp

4. **Statistics**:
   - Total scans performed
   - Files blocked
   - Files allowed

### Security Events

1. **Select "Security Events" tab**
2. **View security incidents**:
   - ID
   - Event type (e.g., DLP_VIOLATION, SYSTEM_START)
   - Severity (HIGH, MEDIUM, LOW, INFO)
   - Description
   - Filename (if applicable)
   - Timestamp
   - Resolved status

### Event Severity Levels

- **HIGH**: Critical security violations (e.g., confidential data detected)
- **MEDIUM**: Moderate security events
- **LOW**: Minor security events
- **INFO**: Informational events (e.g., system startup)

### Using Logs for Analysis

**Identify Patterns**:
- Look for repeated violations from specific users
- Monitor high-frequency scanning activity
- Track attempts to bypass controls

**Audit Trail**:
- Review who scanned what files and when
- Verify DLP system effectiveness
- Generate compliance reports

**Incident Response**:
- Investigate security violations
- Take corrective action
- Document resolution steps

---

## System Monitoring

### Purpose
Monitor system health, view configuration, and access technical information.

### Backend Status

1. **Navigate to System Status**
2. **View Backend Status**:
   - **Online (✅)**: Backend is running and responsive
   - **Offline (❌)**: Backend is not accessible

3. **Health Information**:
   - Status (healthy/unhealthy)
   - Database connection status
   - Last update timestamp

### System Information

View technical details:
- DLP System name
- Algorithm used (SHA-3)
- Backend framework (FastAPI)
- Frontend framework (Streamlit)
- Database type (SQLite)
- System version

### API Endpoints

Reference all available API endpoints:
- Hash operations
- Scan operations
- Database management
- Logging
- Health checks

### Troubleshooting

**Backend Offline**:
- Check if backend server is running
- Verify backend is on port 8000
- Check for error messages in backend terminal

**Database Connection Issues**:
- Verify SQLite database file exists
- Check file permissions
- Restart backend server

**Performance Issues**:
- Check system resources
- Clear old logs if database is large
- Restart services if needed

---

## Troubleshooting

### Common Issues

#### Issue: Backend connection failed
**Solution**:
1. Verify backend is running: `cd backend && python main.py`
2. Check if port 8000 is available
3. Review backend terminal for error messages

#### Issue: File scan fails
**Solution**:
1. Check file size (should be < 100MB for optimal performance)
2. Verify file format is supported
3. Check backend logs for specific error

#### Issue: Hash not found in database
**Solution**:
1. Verify the file was added to confidential database
2. Check if the hash is still active (not deactivated)
3. Ensure you're scanning the exact same file

#### Issue: Dashboard not loading
**Solution**:
1. Refresh the browser page
2. Check if Streamlit is running on port 8501
3. Clear browser cache and try again
4. Restart Streamlit: `streamlit run app.py`

#### Issue: Slow performance
**Solution**:
1. Check system resources (CPU, memory)
2. Reduce file sizes being scanned
3. Clear old scan logs from database
4. Restart backend and frontend services

### Getting Help

1. **Check Documentation**: Review this guide and API documentation
2. **Review Logs**: Check backend and frontend terminal outputs
3. **System Status**: Use the System Status page to diagnose issues
4. **Restart Services**: Try restarting backend and frontend

### Error Messages

**"Backend server is not running"**
- Start the backend server before using the dashboard

**"File too large"**
- Reduce file size or increase upload limits in backend

**"Database error"**
- Check database file permissions
- Restart backend to reinitialize database

**"Hash computation failed"**
- Verify file is not corrupted
- Try with a different file

---

## Best Practices

### Security
1. Regularly update the confidential database
2. Review security logs frequently
3. Investigate all DLP violations promptly
4. Keep the system updated with latest security patches
5. Use strong user identifiers for audit purposes

### Performance
1. Scan files during off-peak hours when possible
2. Regularly clean old scan logs
3. Monitor system resources
4. Use appropriate file sizes for testing

### Compliance
1. Maintain comprehensive audit logs
2. Document all confidential document additions/removals
3. Regular security audits
4. Compliance reporting using log data

### User Training
1. Train users on proper file handling
2. Educate about DLP system purpose
3. Provide clear guidelines for confidential data
4. Regular security awareness training

---

## Support

For additional support or questions:
- Review the technical documentation in `/docs`
- Check the API documentation for integration details
- Consult the threat model for security considerations
- Review security evaluation results for system capabilities
