"""
MongoDB database connection and operations for Smart Task Manager.
"""
import os
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class MongoDB:
    def __init__(self):
        self.client = None
        self.db = None
        self.connect()
    
    def connect(self):
        """Connect to MongoDB database."""
        try:
            mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
            db_name = os.getenv('MONGODB_DB', 'smart_task_manager')
            
            self.client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000)
            self.db = self.client[db_name]
            
            # Test connection
            self.client.admin.command('ping')
            print(f"Connected to MongoDB: {db_name}")
            
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            print("Please make sure MongoDB is running or update MONGODB_URI in .env file")
            # Don't raise the exception, allow the app to start in demo mode
            self.client = None
            self.db = None
    
    def get_collection(self, collection_name):
        """Get a collection from the database."""
        return self.db[collection_name]
    
    def close(self):
        """Close the MongoDB connection."""
        if self.client:
            self.client.close()

# Global database instance
db = MongoDB()

# Collection references - handle case when MongoDB is not available
if db.db is not None:
    users_collection = db.get_collection('users')
    tasks_collection = db.get_collection('tasks')
    notes_collection = db.get_collection('notes')
else:
    # Mock collections for demo mode
    users_collection = None
    tasks_collection = None
    notes_collection = None

def get_user_by_id(user_id):
    """Get user by ID."""
    if users_collection is None:
        return None
    try:
        return users_collection.find_one({'_id': ObjectId(user_id)})
    except Exception:
        return None

def get_task_by_id(task_id):
    """Get task by ID."""
    if tasks_collection is None:
        return None
    try:
        return tasks_collection.find_one({'_id': ObjectId(task_id)})
    except Exception:
        return None

def get_notes_by_task_id(task_id):
    """Get all notes for a specific task."""
    if notes_collection is None:
        return []
    try:
        return list(notes_collection.find({'task_id': ObjectId(task_id)}).sort('created_at', -1))
    except Exception:
        return []
