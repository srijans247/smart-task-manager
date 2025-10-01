# Smart Task Manager API (Flask + MongoDB)

A simple, backend demonstrating users, tasks, and task notes with optional LLM summarization.

## Features
- Users: create/list/get/delete
- Tasks: create/list/get/update/delete; linked to users
- Notes: add/list for a task; optional LLM summarization on note create
- Environment variables via `.env`

## Tech
- Flask
- MongoDB via `pymongo`
- `python-dotenv` for env vars
- Optional: HTTP call to LLM summarization API

## Project Structure
```
project/
├── app.py
├── db_mongo.py
├── requirements.txt
├── env_template.txt      # copy to .env (see below)
├── README.md
└── venv/                 # optional virtual env
```

## Setup

### 1. Environment Setup
Copy the environment template and configure:
```bash
copy env_template.txt .env
```

Edit `.env` with your configuration:
```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=smart_task_manager
FLASK_ENV=development

# Option A: Custom LLM API (you provide the endpoint + key)
LLM_API_ENDPOINT=
LLM_API_KEY=

# Option B: Hugging Face Inference API (free-tier friendly)
HUGGINGFACE_API_TOKEN=
# Optional model override (default: facebook/bart-large-cnn)
HUGGINGFACE_SUMMARY_MODEL=facebook/bart-large-cnn
```

### 2. Install Dependencies
```bash
# Windows PowerShell from project directory
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Start MongoDB
Make sure MongoDB is running locally or update `MONGODB_URI` in `.env` to point to your cluster.

### 4. Run the Application
```bash
python app.py
# App: http://localhost:5000
```

## API Routes

### Users
- `POST /users` - Create user
  ```json
  {
    "username": "alice",
    "email": "alice@example.com"
  }
  ```
- `GET /users` - List all users
- `GET /users/{user_id}` - Get specific user
- `DELETE /users/{user_id}` - Delete user and all their tasks

### Tasks
- `POST /tasks` - Create task
  ```json
  {
    "title": "Finish report",
    "user_id": "USER_ID",
    "due_date": "2025-10-01T18:00:00"  // optional, ISO 8601 format
  }
  ```
- `GET /tasks` - List all tasks
- `GET /tasks?user_id={user_id}` - List tasks for specific user
- `GET /tasks/{task_id}` - Get specific task
- `PUT /tasks/{task_id}` - Update task
  ```json
  {
    "title": "Updated title",  // optional
    "status": "in_progress",   // optional: pending|in_progress|done
    "due_date": "2025-10-01T18:00:00"  // optional, ISO 8601 format
  }
  ```
- `DELETE /tasks/{task_id}` - Delete task and all its notes

### Notes
- `POST /tasks/{task_id}/notes` - Add note to task
  ```json
  {
    "content": "Drafted the executive summary section."
  }
  ```
- `GET /tasks/{task_id}/notes` - List all notes for a task

## Summarization Behavior

Priority order when creating a note:
1. If `LLM_API_ENDPOINT` and `LLM_API_KEY` are set, use that custom summarization API.
2. Else if `HUGGINGFACE_API_TOKEN` is set, call Hugging Face Inference API (default model: `facebook/bart-large-cnn`).
3. Else use a simple offline heuristic (first ~2 sentences or ~200 chars).

## Quick Test with HTTPie (optional)

Install HTTPie:
```bash
pip install httpie
```

Test the API:
```bash
# Create a user
http POST :5000/users username=alice email=alice@example.com

# List users
http GET :5000/users

# Create a task (use returned user_id)
http POST :5000/tasks title="Finish report" user_id==<USER_ID> due_date="2025-10-01T18:00:00"

# List tasks
http GET :5000/tasks

# Add a note to task (use returned task_id)
http POST :5000/tasks/<TASK_ID>/notes content="Drafted the executive summary section."

# List notes for task
http GET :5000/tasks/<TASK_ID>/notes
```

## Notes
- MongoDB must be running locally or change `MONGODB_URI` to your cluster.
- All timestamps are in ISO 8601 format.
- Task status can be: `pending`, `in_progress`, or `done`.
- When deleting a user, all their tasks and notes are also deleted.
- When deleting a task, all its notes are also deleted.
