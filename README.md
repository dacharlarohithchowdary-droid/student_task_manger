# Student Task Manager – Multi-Student Edition

A responsive student task manager with registration, login, logout, private student dashboards and SQLite storage.

## Features
- Student registration with name, email and password
- Login and logout
- Passwords stored as secure password hashes (Werkzeug); plain-text passwords are not saved
- A separate dashboard and task list for each signed-in student
- Add, view, edit, complete/reopen and delete personal tasks
- Dashboard counts for total, pending and completed tasks
- SQLite database created automatically
- Existing tasks from the earlier single-user version are preserved and assigned to the first account registered after upgrading

## Run on Windows
1. Extract this ZIP and open the extracted folder in VS Code.
2. Open the terminal in this folder.
3. Create a virtual environment: `python -m venv venv`
4. Activate it in PowerShell: `.env\Scripts\Activate`
5. Install packages: `python -m pip install -r requirements.txt`
6. Start the app: `python app.py`
7. Visit `http://127.0.0.1:5000`

Register a student account, log in, and add tasks. To test separate dashboards, register another account using a different email address.

## Important
- Keep `tasks.db` in this folder when replacing/updating project files so existing task data can be retained.
- This is a local educational project. Before deploying publicly, set a strong random `SECRET_KEY`, disable Flask debug mode, use HTTPS, add CSRF protection and review production security settings.
