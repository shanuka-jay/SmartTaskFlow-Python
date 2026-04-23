"""
auth.py - Smart TaskFlow Authentication Module
Handles user registration, login, and password security.
"""

import hashlib
import re
from datetime import datetime
from database import get_connection


def hash_password(password):
    """Hash a password using SHA-256 for security."""
    return hashlib.sha256(password.encode()).hexdigest()


def validate_username(username):
    """
    Validate username format.
    Returns (True, "") or (False, "error message")
    """
    if not username or not username.strip():
        return False, "Username cannot be empty."
    if len(username.strip()) < 3:
        return False, "Username must be at least 3 characters."
    if len(username.strip()) > 30:
        return False, "Username must be under 30 characters."
    if not re.match(r'^[a-zA-Z0-9_]+$', username.strip()):
        return False, "Username can only contain letters, numbers, and underscores."
    return True, ""


def validate_password(password):
    """
    Validate password strength.
    Returns (True, "") or (False, "error message")
    """
    if not password:
        return False, "Password cannot be empty."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    return True, ""


def register_user(username, password, full_name=""):
    """
    Register a new user.
    Returns (True, "success message") or (False, "error message")
    """
    username = username.strip()
    full_name = full_name.strip()

    # Validate inputs
    valid, msg = validate_username(username)
    if not valid:
        return False, msg

    valid, msg = validate_password(password)
    if not valid:
        return False, msg

    # Check for duplicate username
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    existing = cursor.fetchone()

    if existing:
        conn.close()
        return False, f"Username '{username}' is already taken. Please choose another."

    # Insert new user
    hashed = hash_password(password)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cursor.execute(
            "INSERT INTO users (username, password, full_name, created_at) VALUES (?, ?, ?, ?)",
            (username, hashed, full_name, created_at)
        )
        conn.commit()
        conn.close()
        return True, f"Account created successfully! Welcome, {full_name or username}!"
    except Exception as e:
        conn.close()
        return False, f"Registration failed: {str(e)}"


def login_user(username, password):
    """
    Authenticate a user.
    Returns (user_dict, "") on success or (None, "error message") on failure.
    """
    username = username.strip()

    if not username:
        return None, "Username cannot be empty."
    if not password:
        return None, "Password cannot be empty."

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        return None, "No account found with that username."

    hashed = hash_password(password)
    if user["password"] != hashed:
        return None, "Incorrect password. Please try again."

    user_dict = {
        "id": user["id"],
        "username": user["username"],
        "full_name": user["full_name"] or user["username"],
        "created_at": user["created_at"]
    }
    return user_dict, "Login successful!"


def change_password(user_id, old_password, new_password):
    """
    Change a user's password.
    Returns (True, "success") or (False, "error message")
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return False, "User not found."

    if row["password"] != hash_password(old_password):
        conn.close()
        return False, "Current password is incorrect."

    valid, msg = validate_password(new_password)
    if not valid:
        conn.close()
        return False, msg

    cursor.execute(
        "UPDATE users SET password = ? WHERE id = ?",
        (hash_password(new_password), user_id)
    )
    conn.commit()
    conn.close()
    return True, "Password changed successfully!"
