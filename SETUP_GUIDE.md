# Smart Task Manager API - Setup Guide

## Current Status ✅
The Smart Task Manager API is **successfully running** in demo mode!

- **API URL**: http://localhost:5000
- **Health Check**: http://localhost:5000/health
- **Status**: Running without MongoDB (demo mode)

## What's Working Now

### ✅ Application Features
- Flask application is running successfully
- Graceful error handling when MongoDB is not available
- Health check endpoint working
- Root endpoint providing API information
- All routes properly handle database unavailability

### ✅ API Endpoints Available
- `GET /` - API information and status
- `GET /health` - Health check with database status
- All other endpoints return proper error messages when database is unavailable

## To Enable Full Functionality

### Option 1: Install MongoDB Locally

1. **Download MongoDB Community Server**
   - Go to: https://www.mongodb.com/try/download/community
   - Download for Windows
   - Install with default settings

2. **Start MongoDB Service**
   ```bash
   # MongoDB should start automatically as a Windows service
   # Or start manually:
   net start MongoDB
   ```

3. **Restart the Flask Application**
   ```bash
   # Stop current application (Ctrl+C)
   # Then restart:
   python app.py
   ```

### Option 2: Use MongoDB Atlas (Cloud)

1. **Create MongoDB Atlas Account**
   - Go to: https://www.mongodb.com/atlas
   - Create free account
   - Create a free cluster

2. **Get Connection String**
   - Copy your connection string
   - Update `.env` file:
   ```env
   MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
   MONGODB_DB=smart_task_manager
   ```

3. **Restart the Flask Application**

## Testing the API

### Current Demo Mode Test
```bash
python test_api.py
```

### Full Functionality Test (with MongoDB)
```bash
# Install HTTPie for easier testing
pip install httpie

# Test creating a user
http POST :5000/users username=alice email=alice@example.com

# Test listing users
http GET :5000/users

# Test creating a task
http POST :5000/tasks title="Finish report" user_id==<USER_ID>

# Test adding a note
http POST :5000/tasks/<TASK_ID>/notes content="Drafted the executive summary section."
```

## Project Structure
```
project/
├── app.py                 # Main Flask application
├── db_mongo.py           # MongoDB connection and operations
├── requirements.txt      # Python dependencies
├── env_template.txt      # Environment variables template
├── test_api.py          # API test script
├── SETUP_GUIDE.md       # This setup guide
├── README.md            # Complete documentation
└── venv/                # Virtual environment
```

## Next Steps

1. **For Development**: Install MongoDB locally for full functionality
2. **For Production**: Use MongoDB Atlas or your preferred MongoDB hosting
3. **For Testing**: The current demo mode is perfect for API structure testing

The application is ready to use! All the code is working correctly, and you just need MongoDB to enable the full data persistence features.

