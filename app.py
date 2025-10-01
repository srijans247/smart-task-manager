"""
Smart Task Manager API - Flask + MongoDB
A simple backend demonstrating users, tasks, and task notes with optional LLM summarization.
"""
import os
import requests
from datetime import datetime
from flask import Flask, request, jsonify
from bson import ObjectId
from dotenv import load_dotenv

from db_mongo import users_collection, tasks_collection, notes_collection, get_user_by_id, get_task_by_id, get_notes_by_task_id, db

# Load environment variables
load_dotenv()

app = Flask(__name__)

def check_database_available():
    """Check if MongoDB is available."""
    return db.db is not None

def database_error_response():
    """Return a consistent error response when database is not available."""
    return jsonify({'error': 'Database not available. Please ensure MongoDB is running.'}), 503

def generate_summary(content):
    """
    Generate summary for note content based on priority order:
    1) Custom LLM API if configured
    2) Hugging Face Inference API if token provided
    3) Simple offline heuristic
    """
    # Option 1: Custom LLM API
    llm_endpoint = os.getenv('LLM_API_ENDPOINT')
    llm_key = os.getenv('LLM_API_KEY')
    
    if llm_endpoint and llm_key:
        try:
            response = requests.post(
                llm_endpoint,
                headers={'Authorization': f'Bearer {llm_key}'},
                json={'text': content},
                timeout=10
            )
            if response.status_code == 200:
                return response.json().get('summary', content[:200])
        except Exception as e:
            print(f"Custom LLM API error: {e}")
    
    # Option 2: Hugging Face Inference API
    hf_token = os.getenv('HUGGINGFACE_API_TOKEN')
    if hf_token:
        try:
            model = os.getenv('HUGGINGFACE_SUMMARY_MODEL', 'facebook/bart-large-cnn')
            response = requests.post(
                f'https://api-inference.huggingface.co/models/{model}',
                headers={'Authorization': f'Bearer {hf_token}'},
                json={'inputs': content},
                timeout=10
            )
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('summary_text', content[:200])
        except Exception as e:
            print(f"Hugging Face API error: {e}")
    
    # Option 3: Simple offline heuristic
    sentences = content.split('. ')
    if len(sentences) >= 2:
        return '. '.join(sentences[:2]) + '.'
    else:
        return content[:200] + ('...' if len(content) > 200 else '')

# User Routes
@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user."""
    if not check_database_available():
        return database_error_response()
    
    data = request.get_json()
    
    if not data or 'username' not in data or 'email' not in data:
        return jsonify({'error': 'Username and email are required'}), 400
    
    # Check if user already exists
    existing_user = users_collection.find_one({'email': data['email']})
    if existing_user:
        return jsonify({'error': 'User with this email already exists'}), 400
    
    user = {
        'username': data['username'],
        'email': data['email'],
        'created_at': datetime.utcnow()
    }
    
    result = users_collection.insert_one(user)
    user['_id'] = str(result.inserted_id)
    user['created_at'] = user['created_at'].isoformat()
    
    return jsonify(user), 201

@app.route('/users', methods=['GET'])
def get_users():
    """Get all users."""
    if not check_database_available():
        return database_error_response()
    
    users = []
    for user in users_collection.find():
        user['_id'] = str(user['_id'])
        user['created_at'] = user['created_at'].isoformat()
        users.append(user)
    
    return jsonify(users)

@app.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user by ID."""
    if not check_database_available():
        return database_error_response()
    
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    user['_id'] = str(user['_id'])
    user['created_at'] = user['created_at'].isoformat()
    
    return jsonify(user)

@app.route('/users/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user and all their tasks."""
    if not check_database_available():
        return database_error_response()
    
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Delete all tasks for this user
    tasks_collection.delete_many({'user_id': ObjectId(user_id)})
    
    # Delete all notes for tasks of this user
    task_ids = [task['_id'] for task in tasks_collection.find({'user_id': ObjectId(user_id)})]
    if task_ids:
        notes_collection.delete_many({'task_id': {'$in': task_ids}})
    
    # Delete the user
    users_collection.delete_one({'_id': ObjectId(user_id)})
    
    return jsonify({'message': 'User deleted successfully'})

# Task Routes
@app.route('/tasks', methods=['POST'])
def create_task():
    """Create a new task."""
    data = request.get_json()
    
    if not data or 'title' not in data or 'user_id' not in data:
        return jsonify({'error': 'Title and user_id are required'}), 400
    
    # Check if user exists
    user = get_user_by_id(data['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    task = {
        'title': data['title'],
        'user_id': ObjectId(data['user_id']),
        'status': 'pending',
        'created_at': datetime.utcnow()
    }
    
    if 'due_date' in data:
        try:
            task['due_date'] = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': 'Invalid due_date format. Use ISO 8601 format'}), 400
    
    result = tasks_collection.insert_one(task)
    task['_id'] = str(result.inserted_id)
    task['user_id'] = str(task['user_id'])
    task['created_at'] = task['created_at'].isoformat()
    if 'due_date' in task:
        task['due_date'] = task['due_date'].isoformat()
    
    return jsonify(task), 201

@app.route('/tasks', methods=['GET'])
def get_tasks():
    """Get tasks, optionally filtered by user_id."""
    user_id = request.args.get('user_id')
    
    query = {}
    if user_id:
        query['user_id'] = ObjectId(user_id)
    
    tasks = []
    for task in tasks_collection.find(query):
        task['_id'] = str(task['_id'])
        task['user_id'] = str(task['user_id'])
        task['created_at'] = task['created_at'].isoformat()
        if 'due_date' in task:
            task['due_date'] = task['due_date'].isoformat()
        tasks.append(task)
    
    return jsonify(tasks)

@app.route('/tasks/<task_id>', methods=['GET'])
def get_task(task_id):
    """Get a specific task by ID."""
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    task['_id'] = str(task['_id'])
    task['user_id'] = str(task['user_id'])
    task['created_at'] = task['created_at'].isoformat()
    if 'due_date' in task:
        task['due_date'] = task['due_date'].isoformat()
    
    return jsonify(task)

@app.route('/tasks/<task_id>', methods=['PUT'])
def update_task(task_id):
    """Update a task."""
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    update_data = {}
    
    if 'title' in data:
        update_data['title'] = data['title']
    
    if 'status' in data:
        if data['status'] not in ['pending', 'in_progress', 'done']:
            return jsonify({'error': 'Status must be pending, in_progress, or done'}), 400
        update_data['status'] = data['status']
    
    if 'due_date' in data:
        try:
            update_data['due_date'] = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': 'Invalid due_date format. Use ISO 8601 format'}), 400
    
    if update_data:
        update_data['updated_at'] = datetime.utcnow()
        tasks_collection.update_one(
            {'_id': ObjectId(task_id)},
            {'$set': update_data}
        )
    
    # Return updated task
    updated_task = get_task_by_id(task_id)
    updated_task['_id'] = str(updated_task['_id'])
    updated_task['user_id'] = str(updated_task['user_id'])
    updated_task['created_at'] = updated_task['created_at'].isoformat()
    if 'due_date' in updated_task:
        updated_task['due_date'] = updated_task['due_date'].isoformat()
    if 'updated_at' in updated_task:
        updated_task['updated_at'] = updated_task['updated_at'].isoformat()
    
    return jsonify(updated_task)

@app.route('/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task and all its notes."""
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    # Delete all notes for this task
    notes_collection.delete_many({'task_id': ObjectId(task_id)})
    
    # Delete the task
    tasks_collection.delete_one({'_id': ObjectId(task_id)})
    
    return jsonify({'message': 'Task deleted successfully'})

# Note Routes
@app.route('/tasks/<task_id>/notes', methods=['POST'])
def create_note(task_id):
    """Create a new note for a task."""
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    data = request.get_json()
    if not data or 'content' not in data:
        return jsonify({'error': 'Content is required'}), 400
    
    # Generate summary
    summary = generate_summary(data['content'])
    
    note = {
        'task_id': ObjectId(task_id),
        'content': data['content'],
        'summary': summary,
        'created_at': datetime.utcnow()
    }
    
    result = notes_collection.insert_one(note)
    note['_id'] = str(result.inserted_id)
    note['task_id'] = str(note['task_id'])
    note['created_at'] = note['created_at'].isoformat()
    
    return jsonify(note), 201

@app.route('/tasks/<task_id>/notes', methods=['GET'])
def get_notes(task_id):
    """Get all notes for a specific task."""
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    notes = get_notes_by_task_id(task_id)
    
    for note in notes:
        note['_id'] = str(note['_id'])
        note['task_id'] = str(note['task_id'])
        note['created_at'] = note['created_at'].isoformat()
    
    return jsonify(notes)

# Health check route
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    if check_database_available():
        return jsonify({'status': 'healthy', 'database': 'connected'})
    else:
        return jsonify({'status': 'degraded', 'database': 'disconnected'}), 503

# Root route with helpful information
@app.route('/', methods=['GET'])
def root():
    """Root endpoint with API information."""
    if check_database_available():
        return jsonify({
            'message': 'Smart Task Manager API is running',
            'database': 'connected',
            'endpoints': {
                'users': '/users',
                'tasks': '/tasks',
                'notes': '/tasks/{task_id}/notes',
                'health': '/health'
            }
        })
    else:
        return jsonify({
            'message': 'Smart Task Manager API is running in demo mode',
            'database': 'disconnected - MongoDB not available',
            'note': 'Please start MongoDB to use full functionality',
            'endpoints': {
                'health': '/health'
            }
        }), 503

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("Starting Smart Task Manager API...")
    if check_database_available():
        print("[OK] Database connected - Full functionality available")
    else:
        print("[WARNING] Database not available - Running in demo mode")
        print("   To enable full functionality, start MongoDB and restart the application")
    print("API available at: http://localhost:5000")
    print("Health check: http://localhost:5000/health")
    app.run(debug=True, host='0.0.0.0', port=5000)
