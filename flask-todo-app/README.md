# Flask Full-Stack To-Do Application

A small authenticated task manager built with Flask and SQLite. Users can register, log in, create tasks, view their own tasks, mark them complete, edit them, and delete them.

## Features
- Password hashing with Werkzeug
- Session-based authentication
- Per-user task ownership checks
- Create, read, update and delete (CRUD)
- Server-side validation and CSRF protection
- SQLite persistence

## Run locally
```bash
cd flask-todo-app
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="replace-this-with-a-long-random-value"
flask --app app run --debug
```
Open http://127.0.0.1:5000. On Windows PowerShell use `$env:SECRET_KEY="..."`.

The database is created automatically as `todo.db`. For production, set a strong secret key, disable debug mode, use HTTPS, and configure a production WSGI server.
