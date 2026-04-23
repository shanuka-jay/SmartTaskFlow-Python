"""
task_manager.py - Smart TaskFlow Task Management Module
Handles all CRUD operations and task-related logic.
"""

from datetime import datetime, date
from database import get_connection

# Default categories
DEFAULT_CATEGORIES = ["Study", "Work", "Personal", "Shopping", "Urgent"]

# Priority levels
PRIORITIES = ["High", "Medium", "Low"]

# Status options
STATUSES = ["Pending", "In Progress", "On Hold", "Completed"]


def get_today():
    """Return today's date as a string."""
    return date.today().strftime("%Y-%m-%d")


def parse_due_date(due_date_str):
    """Try to parse a due date string, return None if invalid."""
    if not due_date_str or not due_date_str.strip():
        return None
    try:
        datetime.strptime(due_date_str.strip(), "%Y-%m-%d")
        return due_date_str.strip()
    except ValueError:
        return None


def is_overdue(due_date_str, status):
    """Check if a task is overdue. Only non-completed tasks can be overdue."""
    if not due_date_str or status == "Completed":
        return False
    try:
        due = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        return due < date.today()
    except ValueError:
        return False


def is_due_today(due_date_str, status):
    """Check if a task is due today. Only non-completed tasks can be due today."""
    if not due_date_str or status == "Completed":
        return False
    try:
        due = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        return due == date.today()
    except ValueError:
        return False


def add_task(user_id, title, description="", category="Personal",
             priority="Medium", due_date=""):
    """
    Add a new task.
    Returns (True, task_id) or (False, "error message")
    """
    # Validate title
    if not title or not title.strip():
        return False, "Task title cannot be empty."
    if len(title.strip()) > 200:
        return False, "Task title is too long (max 200 characters)."

    # Validate category
    category = category.strip() if category else "Personal"

    # Validate priority
    if priority not in PRIORITIES:
        priority = "Medium"

    # Validate due_date
    parsed_date = parse_due_date(due_date)

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO tasks (user_id, title, description, category, priority, due_date, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 'Pending', ?)
        """, (user_id, title.strip(), description.strip(), category, priority, parsed_date, created_at))
        conn.commit()
        task_id = cursor.lastrowid
        conn.close()
        return True, task_id
    except Exception as e:
        conn.close()
        return False, f"Failed to add task: {str(e)}"


def get_all_tasks(user_id, sort_by="created_at", order="DESC"):
    """Get all tasks for a user, sorted as specified."""
    allowed_sorts = ["created_at", "due_date", "priority", "title", "status"]
    if sort_by not in allowed_sorts:
        sort_by = "created_at"

    # Priority sort helper (custom ordering)
    conn = get_connection()
    cursor = conn.cursor()

    if sort_by == "priority":
        cursor.execute("""
            SELECT * FROM tasks WHERE user_id = ?
            ORDER BY CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Low' THEN 3
                ELSE 4 END
        """, (user_id,))
    else:
        query = f"SELECT * FROM tasks WHERE user_id = ? ORDER BY {sort_by} {order}"
        cursor.execute(query, (user_id,))

    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_task_by_id(task_id, user_id):
    """Get a single task by ID (must belong to user)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def update_task(task_id, user_id, title, description, category, priority, due_date):
    """
    Update an existing task.
    Returns (True, "success") or (False, "error message")
    """
    if not title or not title.strip():
        return False, "Task title cannot be empty."

    parsed_date = parse_due_date(due_date)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE tasks SET title=?, description=?, category=?, priority=?, due_date=?
            WHERE id=? AND user_id=?
        """, (title.strip(), description.strip(), category, priority, parsed_date, task_id, user_id))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        if affected == 0:
            return False, "Task not found or you don't have permission to edit it."
        return True, "Task updated successfully!"
    except Exception as e:
        conn.close()
        return False, f"Failed to update task: {str(e)}"


def delete_task(task_id, user_id):
    """
    Delete a task.
    Returns (True, "success") or (False, "error message")
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        if affected == 0:
            return False, "Task not found."
        return True, "Task deleted successfully!"
    except Exception as e:
        conn.close()
        return False, f"Failed to delete task: {str(e)}"


def mark_task_completed(task_id, user_id):
    """Mark a task as Completed."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET status='Completed' WHERE id=? AND user_id=?",
        (task_id, user_id)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def mark_task_pending(task_id, user_id):
    """Mark a task as Pending."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET status='Pending' WHERE id=? AND user_id=?",
        (task_id, user_id)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def update_task_status(task_id, user_id, new_status):
    """Update task status to any valid status."""
    if new_status not in STATUSES:
        return False
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET status=? WHERE id=? AND user_id=?",
        (new_status, task_id, user_id)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def search_tasks(user_id, keyword):
    """Search tasks by title or description."""
    keyword = f"%{keyword.strip()}%"
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM tasks
        WHERE user_id=? AND (title LIKE ? OR description LIKE ? OR category LIKE ?)
        ORDER BY created_at DESC
    """, (user_id, keyword, keyword, keyword))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def filter_tasks(user_id, category=None, status=None, priority=None):
    """Filter tasks by category, status, or priority."""
    query = "SELECT * FROM tasks WHERE user_id=?"
    params = [user_id]

    if category and category != "All":
        query += " AND category=?"
        params.append(category)
    if status and status != "All":
        query += " AND status=?"
        params.append(status)
    if priority and priority != "All":
        query += " AND priority=?"
        params.append(priority)

    query += " ORDER BY created_at DESC"

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_dashboard_stats(user_id):
    """Get summary statistics for the dashboard."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id=?", (user_id,))
    total = cursor.fetchone()[0]

    # Count each status
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id=? AND status='Pending'", (user_id,))
    pending = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id=? AND status='In Progress'", (user_id,))
    in_progress = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id=? AND status='On Hold'", (user_id,))
    on_hold = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id=? AND status='Completed'", (user_id,))
    completed = cursor.fetchone()[0]

    # Overdue: non-completed tasks with due_date < today
    today = get_today()
    cursor.execute("""
        SELECT COUNT(*) FROM tasks
        WHERE user_id=? AND status != 'Completed' AND due_date IS NOT NULL AND due_date < ?
    """, (user_id, today))
    overdue = cursor.fetchone()[0]

    # Due today: non-completed tasks with due_date = today
    cursor.execute("""
        SELECT COUNT(*) FROM tasks
        WHERE user_id=? AND status != 'Completed' AND due_date=?
    """, (user_id, today))
    due_today = cursor.fetchone()[0]

    conn.close()

    progress = round((completed / total * 100), 1) if total > 0 else 0.0

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "in_progress": in_progress,
        "on_hold": on_hold,
        "overdue": overdue,
        "due_today": due_today,
        "progress": progress
    }


def export_tasks_to_txt(user_id, filepath):
    """Export all tasks to a TXT file."""
    tasks = get_all_tasks(user_id)
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write("     SMART TASKFLOW - Task Export Report\n")
            f.write(f"     Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")

            if not tasks:
                f.write("No tasks found.\n")
            else:
                for i, task in enumerate(tasks, 1):
                    f.write(f"Task #{i}\n")
                    f.write(f"  Title      : {task['title']}\n")
                    f.write(f"  Description: {task['description'] or 'N/A'}\n")
                    f.write(f"  Category   : {task['category']}\n")
                    f.write(f"  Priority   : {task['priority']}\n")
                    f.write(f"  Due Date   : {task['due_date'] or 'Not set'}\n")
                    f.write(f"  Status     : {task['status']}\n")
                    f.write(f"  Created    : {task['created_at']}\n")
                    f.write("-" * 40 + "\n")
        return True, f"Exported {len(tasks)} tasks to {filepath}"
    except Exception as e:
        return False, f"Export failed: {str(e)}"


def export_tasks_to_csv(user_id, filepath):
    """Export all tasks to a CSV file."""
    import csv
    tasks = get_all_tasks(user_id)
    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Title", "Description", "Category",
                             "Priority", "Due Date", "Status", "Created At"])
            for task in tasks:
                writer.writerow([
                    task["id"], task["title"], task["description"],
                    task["category"], task["priority"],
                    task["due_date"] or "", task["status"], task["created_at"]
                ])
        return True, f"Exported {len(tasks)} tasks to {filepath}"
    except Exception as e:
        return False, f"Export failed: {str(e)}"


def get_user_categories(user_id):
    """Get all unique categories used by a user (including defaults)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM tasks WHERE user_id=?", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    user_cats = [row[0] for row in rows]
    all_cats = list(DEFAULT_CATEGORIES)
    for cat in user_cats:
        if cat not in all_cats:
            all_cats.append(cat)
    return all_cats
