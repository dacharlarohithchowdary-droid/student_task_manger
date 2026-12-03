from pathlib import Path
import os
import re
import sqlite3
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Set SECRET_KEY as an environment variable before deploying this app.
app.secret_key = os.environ.get("SECRET_KEY", "change-this-local-development-secret-key")

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tasks.db"


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Create tables and safely upgrade an older single-user tasks database."""
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)

        columns = {
            row["name"] for row in db.execute("PRAGMA table_info(tasks)").fetchall()
        }
        if "user_id" not in columns:
            db.execute("ALTER TABLE tasks ADD COLUMN user_id INTEGER REFERENCES users(id)")

        db.execute(
            "CREATE INDEX IF NOT EXISTS idx_tasks_user_id ON tasks(user_id)"
        )


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access your dashboard.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password or not confirm_password:
            flash("Please fill in all fields.", "error")
        elif len(name) > 80:
            flash("Name must be 80 characters or fewer.", "error")
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Please enter a valid email address.", "error")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
        elif password != confirm_password:
            flash("The passwords do not match.", "error")
        else:
            password_hash = generate_password_hash(password)
            try:
                with get_db() as db:
                    cursor = db.execute(
                        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                        (name, email, password_hash)
                    )
                    new_user_id = cursor.lastrowid

                    # Preserve tasks created in the previous single-user version.
                    # Assign any unowned legacy tasks to the first account created.
                    db.execute(
                        "UPDATE tasks SET user_id = ? WHERE user_id IS NULL",
                        (new_user_id,)
                    )
                flash("Registration successful. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("An account with that email already exists.", "error")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with get_db() as db:
            user = db.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            return redirect(url_for("dashboard"))

        flash("Incorrect email or password. Please try again.", "error")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]
    with get_db() as db:
        tasks = db.execute(
            """SELECT * FROM tasks
               WHERE user_id = ?
               ORDER BY completed ASC,
               CASE WHEN due_date IS NULL OR due_date = '' THEN 1 ELSE 0 END,
               due_date ASC, id DESC""",
            (user_id,)
        ).fetchall()
        total = db.execute(
            "SELECT COUNT(*) FROM tasks WHERE user_id = ?", (user_id,)
        ).fetchone()[0]
        completed = db.execute(
            "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND completed = 1",
            (user_id,)
        ).fetchone()[0]

    return render_template(
        "index.html", tasks=tasks, total=total,
        pending=total - completed, completed=completed
    )


@app.route("/add", methods=["POST"])
@login_required
def add_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    due_date = request.form.get("due_date", "").strip()

    if not title:
        flash("Please enter a task title.", "error")
    else:
        with get_db() as db:
            db.execute(
                "INSERT INTO tasks (title, description, due_date, user_id) VALUES (?, ?, ?, ?)",
                (title, description, due_date, session["user_id"])
            )
        flash("Your task was added successfully.", "success")
    return redirect(url_for("dashboard"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
@login_required
def toggle_task(task_id):
    with get_db() as db:
        db.execute(
            """UPDATE tasks
               SET completed = CASE WHEN completed = 1 THEN 0 ELSE 1 END
               WHERE id = ? AND user_id = ?""",
            (task_id, session["user_id"])
        )
    return redirect(url_for("dashboard"))


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    with get_db() as db:
        task = db.execute(
            "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, session["user_id"])
        ).fetchone()

        if task is None:
            flash("Task not found.", "error")
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            due_date = request.form.get("due_date", "").strip()

            if not title:
                flash("Task title cannot be empty.", "error")
                return render_template("edit.html", task=task)

            db.execute(
                """UPDATE tasks SET title = ?, description = ?, due_date = ?
                   WHERE id = ? AND user_id = ?""",
                (title, description, due_date, task_id, session["user_id"])
            )
            flash("Task updated successfully.", "success")
            return redirect(url_for("dashboard"))

    return render_template("edit.html", task=task)


@app.route("/delete/<int:task_id>", methods=["POST"])
@login_required
def delete_task(task_id):
    with get_db() as db:
        db.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, session["user_id"])
        )
    flash("Task deleted.", "success")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
