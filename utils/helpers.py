import os
import sqlite3
from functools import wraps
from flask import current_app, session, redirect, url_for, flash

def get_db():
    connection = sqlite3.connect(current_app.config["DATABASE"])
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    os.makedirs(os.path.dirname(current_app_database()), exist_ok=True)
    db = sqlite3.connect(current_app_database())
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    db.commit()
    db.close()

def current_app_database():
    # Import inside the function to avoid circular imports at module load.
    from flask import current_app
    return current_app.config["DATABASE"]

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped_view
