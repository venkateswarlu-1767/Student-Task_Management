# Student Task Management System

A beginner-friendly full-stack web application built with HTML, CSS, JavaScript, Python Flask, and SQLite.

## Features
- User registration and login
- Password hashing
- Add, view, edit, and delete personal tasks
- Set task deadlines
- Track Pending, In Progress, and Completed status

## Requirements
- Python 3.9+
- Flask

## Setup

1. Open this folder in VS Code.
2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   ```

   Windows PowerShell:

   ```powershell
   .\\venv\\Scripts\\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:

   ```bash
   python app.py
   ```

5. Open `http://127.0.0.1:5000` in your browser.

The SQLite database and its tables are created automatically in the `database` folder when the application runs.

## Project structure

- `app.py` - Flask routes and application logic
- `database.py` - SQLite connection and table setup
- `database/tasks.db` - Local database file (created automatically)
- `templates/` - HTML pages
- `static/css/` - Stylesheets
- `static/js/` - JavaScript
