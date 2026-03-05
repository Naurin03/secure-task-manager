from flask import Flask, render_template, request, redirect, session
import sqlite3
import bcrypt

app = Flask(__name__)
app.secret_key = "a9f8s7d6f5g4h3j2k1l0randomsecurekey"
  # Needed for sessions

# Create database if it doesn't exist
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            task TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = c.fetchone()
        conn.close()

        if user and bcrypt.checkpw(password.encode("utf-8"), user[2]):
            session["username"] = username
            return redirect("/dashboard")
        else:
            return "Invalid username or password"

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        if len(username) < 3 or len(password) < 6:
            return "Username must be 3+ characters and password 6+ characters."

        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

        try:
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", 
                      (username, hashed_password))
            conn.commit()
            conn.close()
            return redirect("/")
        except:
            return "Username already exists!"

    return render_template("register.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "username" not in session:
        return redirect("/")

    username = session["username"]

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    # Add new task
    if request.method == "POST":
        task = request.form["task"].strip()

    if task:
        c.execute("INSERT INTO tasks (username, task) VALUES (?, ?)", 
                  (username, task))
        conn.commit()

    # Get user tasks
    c.execute("SELECT * FROM tasks WHERE username = ?", (username,))
    tasks = c.fetchall()

    conn.close()

    return render_template("dashboard.html", username=username, tasks=tasks)


@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
