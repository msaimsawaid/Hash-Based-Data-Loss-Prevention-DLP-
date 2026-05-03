# Quick Start Guide - Hash-Based DLP System

Get the Hash-Based DLP System up and running in 5 minutes.

## Prerequisites
- Python 3.8 or higher
- pip package manager
- Terminal/command prompt access

## Installation

### 1. Clone/Extract the Project
Navigate to the project directory:
```bash
cd HushHash
```

### 2. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Install Frontend Dependencies
```bash
cd ../frontend
pip install -r requirements.txt
```

## Running the System

### Step 1: Start the Backend
Open a terminal and run:
```bash
cd backend
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal open.**

### Step 2: Start the Frontend
Open a new terminal and run:
```bash
cd frontend
streamlit run app.py
```

The dashboard will open automatically in your browser at `http://localhost:8501`

## First-Time Setup

### 1. Add a Confidential Document
1. In the dashboard, go to **Confidential Database**
2. Click the **Add Confidential File** tab
3. Upload the sample confidential file: `../data/Confidential.txt`
4. Add description: "Sample confidential document"
5. Add category: "Test"
6. Click **➕ Add to Database**

### 2. Test the Scanner
1. Go to **File Scanner** page
2. Upload the confidential file: `../data/Confidential.txt`
3. Click **🔍 Scan File**
4. You should see: **⚠️ CONFIDENTIAL DATA DETECTED!**

### 3. Test with Public File
1. Upload the public file: `../data/Public.txt`
2. Click **🔍 Scan File**
3. You should see: **✅ File is Safe**

## Stopping the System

1. Close the browser tab
2. Press `Ctrl+C` in the frontend terminal
3. Press `Ctrl+C` in the backend terminal

## Next Steps

- Read the full [User Guide](User_Guide.md) for detailed instructions
- Check the [API Documentation](API_Documentation.md) for integration
- Review the [Security Evaluation](Security_Evaluation.md) for test results
- Explore the [Threat Model](Threat_Model.md) for security analysis

## Troubleshooting

**Backend won't start:**
- Check if port 8000 is already in use
- Verify Python 3.8+ is installed
- Run `pip install -r requirements.txt` again

**Frontend won't start:**
- Check if port 8501 is already in use
- Verify backend is running first
- Run `pip install -r requirements.txt` again

**Backend connection error:**
- Ensure backend is running before starting frontend
- Check backend terminal for errors
- Try restarting both services

## Quick Reference

**Backend URL**: http://localhost:8000  
**Frontend URL**: http://localhost:8501  
**API Docs**: http://localhost:8000/docs

**Key Files:**
- Backend: `backend/main.py`
- Frontend: `frontend/app.py`
- Crypto Core: `backend/crypto_core.py`
- Database: `backend/dlp_system.db` (auto-created)

**Sample Data:**
- Confidential: `data/Confidential.txt`
- Public: `data/Public.txt`
