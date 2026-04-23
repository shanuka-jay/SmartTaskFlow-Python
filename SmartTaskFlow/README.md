# ✅ Smart TaskFlow
### Modern Python To-Do List Management System
**Python Individual Project | Shanuka**

---

## 📋 Project Overview

Smart TaskFlow is a full-featured task management application built with Python and Tkinter. It allows users to register, login, and manage their personal tasks with categories, priorities, due dates, and real-time progress tracking.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🔐 Authentication | Register, Login, Logout with password hashing |
| 🏠 Dashboard | Live stats: total, completed, pending, overdue tasks |
| ➕ Add Tasks | Title, description, category, priority, due date |
| 📋 View Tasks | Treeview table with color-coded status |
| ✎ Edit Tasks | Update any task detail |
| 🗑 Delete Tasks | With confirmation dialog |
| ✓ Mark Complete | Toggle between Pending and Completed |
| 🔍 Search | Find tasks by keyword |
| 🔽 Filter & Sort | Filter by category/status/priority, sort by date/priority |
| 📊 Reports | Summary stats + bar chart + export |
| 💾 Export | Save tasks as TXT or CSV file |
| ⚙️ Settings | Change password, reset tasks, switch theme |
| 🌙 Dark Mode | Toggle light/dark theme |

---

## 🛠 Tech Stack

- **Language**: Python 3.8+
- **GUI**: Tkinter + ttk
- **Database**: SQLite3
- **Security**: SHA-256 password hashing
- **Storage**: taskflow.db (auto-created)

---

## 📁 File Structure

```
taskflow_project/
├── main.py          # Entry point - run this file
├── database.py      # SQLite database setup
├── auth.py          # User registration & login
├── task_manager.py  # Task CRUD & business logic
├── ui.py            # All GUI windows & pages
├── utils.py         # Helper functions & themes
├── taskflow.db      # Auto-created on first run
└── README.md        # This file
```

---

## ▶️ How to Run

### Requirements
- Python 3.8 or higher
- No external libraries needed (uses only built-in modules)

### Steps

1. **Open VS Code** or any terminal

2. **Navigate to project folder:**
   ```bash
   cd taskflow_project
   ```

3. **Run the application:**
   ```bash
   python main.py
   ```

4. **First time?** Click **Register** to create an account, then **Login**

---

## 🗄️ Database Design

### Table: `users`
| Column | Type | Description |
|---|---|---|
| id | INTEGER | Primary key, auto-increment |
| username | TEXT | Unique username |
| password | TEXT | SHA-256 hashed password |
| full_name | TEXT | Display name |
| created_at | TEXT | Registration timestamp |

### Table: `tasks`
| Column | Type | Description |
|---|---|---|
| id | INTEGER | Primary key, auto-increment |
| user_id | INTEGER | Foreign key → users.id |
| title | TEXT | Task title |
| description | TEXT | Optional details |
| category | TEXT | Study/Work/Personal/Shopping/Urgent |
| priority | TEXT | High/Medium/Low |
| due_date | TEXT | YYYY-MM-DD format |
| status | TEXT | Pending or Completed |
| created_at | TEXT | Creation timestamp |

---

## ✅ Test Cases

| # | Test | Expected Result |
|---|---|---|
| 1 | Register new user | Account created, login works |
| 2 | Register duplicate username | Error: username taken |
| 3 | Login with correct credentials | Dashboard opens |
| 4 | Login with wrong password | Error message shown |
| 5 | Add task with empty title | Validation error |
| 6 | Add task with valid data | Task appears in list |
| 7 | Edit task and save | Task updated in DB |
| 8 | Delete task | Task removed from list |
| 9 | Mark task complete | Status changes, color changes |
| 10 | Search by keyword | Matching tasks shown |
| 11 | Restart app and login | All tasks still there |
| 12 | Export to CSV | File saved successfully |

---

## 🔒 Security Features

- Passwords hashed with SHA-256 (never stored as plain text)
- Input validation on all forms
- Confirm dialogs before destructive actions
- User data isolated by user_id

---

## 🎨 UI Features

- Modern blue/white color scheme
- Full dark mode support
- Sidebar navigation
- Color-coded tasks (red = overdue, orange = due today, green = completed)
- Hover effects on all buttons
- Responsive treeview with sorting

---

## 🔮 Future Improvements

- Email reminders for due tasks
- Subtasks / task dependencies
- Calendar view for due dates
- Cloud sync / backup
- Mobile app version
- Task sharing between users
- Recurring tasks
- Notification system

---

## 👤 Author

**Shanuka** | Python Individual Project  
Submitted: April 2025
