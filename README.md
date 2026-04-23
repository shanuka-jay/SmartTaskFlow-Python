# Smart TaskFlow 🚀

Smart TaskFlow is a modern Python desktop task management system designed to help users organize daily activities, manage deadlines, and improve productivity through a clean and interactive interface. The application is fully offline, lightweight, and built using only Python standard libraries.

---

## 📌 Overview

This project was developed as an individual academic software project to demonstrate practical knowledge in:

- Python Programming  
- GUI Development with Tkinter  
- SQLite Database Management  
- Secure Authentication  
- CRUD Operations  
- Software Engineering Principles  
- Desktop Application Development  

Smart TaskFlow allows users to securely register, log in, and manage their personal tasks with advanced productivity tools.

---

## ✨ Features

### 🔐 User Authentication

- Register new accounts  
- Secure login system  
- SHA-256 password hashing  
- Change password feature  
- Logout support  

### ✅ Task Management

- Add new tasks  
- Edit existing tasks  
- Delete tasks with confirmation  
- Task categories  
- Priority levels (High / Medium / Low)  
- Due date management  
- Creation timestamp tracking  

### 📌 Task Status Workflow

Each task can be managed through the following stages:

- Pending  
- In Progress  
- On Hold  
- Completed  

### 📊 Smart Dashboard

Live statistics including:

- Total Tasks  
- Completed Tasks  
- Pending Tasks  
- In Progress Tasks  
- On Hold Tasks  
- Overdue Tasks  
- Due Today Tasks  
- Completion Percentage Progress Bar  
- Recent Tasks Overview  

### 🔍 Search, Filter & Sort

- Search by keyword  
- Filter by category  
- Filter by status  
- Filter by priority  
- Combined filtering support  
- Sort by title  
- Sort by due date  
- Sort by created date  
- Sort by priority  

### 📁 Reports & Export

- Export tasks to CSV  
- Export tasks to TXT  
- Timestamped reports  
- Task summaries  

### 🎨 Themes & Settings

- Light Mode  
- Dark Mode  
- Instant theme switching  
- Change Password  
- Reset All Tasks  

---

## 🛠️ Technologies Used

| Technology | Purpose |
|-----------|---------|
| Python 3.x | Core Programming |
| Tkinter | GUI Interface |
| SQLite3 | Local Database |
| hashlib | Password Security |
| csv | Data Export |
| datetime | Date Handling |
| os | File Operations |
| re | Input Validation |


## 📂 Project Structure

```bash
SmartTaskFlow/
│── main.py
│── database.py
│── auth.py
│── task_manager.py
│── ui.py
│── utils.py
│── taskflow.db
│── README.md
```
## 🚀 Installation & Run

### Requirements

- Python 3.8 or higher  
- Windows 10 / Windows 11  

### Run Project

- python main.py

## 💾 Database

- All data is stored locally using SQLite: taskflow.db
- No internet connection required
- Automatic data persistence between sessions

## 🔒 Security Features

- Passwords stored as SHA-256 hashes
- Parameterized SQL queries
- Private user task separation
- No plaintext credentials
- Local secure offline storage

##⚡ Performance Goals

- Fast application startup
- Lightweight resource usage
- Quick database operations
- Smooth desktop UI experience
  
## 🎯 Purpose of Project

Smart TaskFlow was created to solve everyday personal task organization problems while showcasing a complete desktop software solution using Python.

## 📸 Key Highlights

✔ Modern Desktop UI
✔ Fast Performance
✔ Fully Offline
✔ Easy to Use
✔ Lightweight
✔ No External Libraries Required
✔ Secure Authentication
✔ Smart Productivity Dashboard

## 👨‍💻 Author

- Shanuka Jayakodi

## ⭐ Support

If you like this project:

  - Star this repository ⭐
  - Share feedback
  - Improve and contribute
    
## 📜 License

This project is for educational and personal learning purposes.
