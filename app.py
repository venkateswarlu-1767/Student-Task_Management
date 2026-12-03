from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import init_db, get_db

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

@app.before_request
def setup():
    init_db()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        if not username or not email or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))
        with get_db() as con:
            try:
                con.execute(
                    "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                    (username, email, generate_password_hash(password))
                )
                con.commit()
            except Exception:
                flash("Username or email already exists.", "error")
                return redirect(url_for("register"))
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identity = request.form["identity"].strip()
        password = request.form["password"]
        with get_db() as con:
            user = con.execute(
                "SELECT * FROM users WHERE username = ? OR email = ?",
                (identity, identity.lower())
            ).fetchone()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username/email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

def logged_in():
    return "user_id" in session

@app.route("/dashboard")
def dashboard():
    if not logged_in():
        return redirect(url_for("login"))
    with get_db() as con:
        tasks = con.execute(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY deadline",
            (session["user_id"],)
        ).fetchall()
    return render_template("dashboard.html", tasks=tasks)

@app.route("/tasks/add", methods=["GET", "POST"])
def add_task():
    if not logged_in():
        return redirect(url_for("login"))
    if request.method == "POST":
        title = request.form["title"].strip()
        description = request.form.get("description", "").strip()
        deadline = request.form.get("deadline", "")
        if not title:
            flash("Task title is required.", "error")
            return redirect(url_for("add_task"))
        with get_db() as con:
            con.execute(
                "INSERT INTO tasks (user_id, title, description, deadline, status) VALUES (?, ?, ?, ?, ?)",
                (session["user_id"], title, description, deadline, "Pending")
            )
            con.commit()
        flash("Task added.", "success")
        return redirect(url_for("dashboard"))
    return render_template("add_task.html")

@app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    if not logged_in():
        return redirect(url_for("login"))
    with get_db() as con:
        task = con.execute(
            "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, session["user_id"])
        ).fetchone()
        if task is None:
            flash("Task not found.", "error")
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            con.execute(
                """UPDATE tasks SET title=?, description=?, deadline=?, status=?
                   WHERE id=? AND user_id=?""",
                (request.form["title"].strip(),
                 request.form.get("description", "").strip(),
                 request.form.get("deadline", ""),
                 request.form["status"], task_id, session["user_id"])
            )
            con.commit()
            flash("Task updated.", "success")
            return redirect(url_for("dashboard"))
    return render_template("edit_task.html", task=task)

@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    if not logged_in():
        return redirect(url_for("login"))
    with get_db() as con:
        con.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, session["user_id"])
        )
        con.commit()
    flash("Task deleted.", "success")
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
