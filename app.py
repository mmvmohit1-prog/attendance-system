from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "attendance_secret"

def get_db():
    return sqlite3.connect("database.db")

# ---------- DATABASE SETUP ----------
def init_db():
    con = get_db()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT,
        password TEXT,
        role TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY,
        name TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        student_id INTEGER,
        date TEXT,
        status TEXT
    )
    """)

    # Insert demo data (run only once)
    cur.execute("INSERT OR IGNORE INTO users VALUES (1,'teacher','123','teacher')")
    cur.execute("INSERT OR IGNORE INTO users VALUES (2,'student','123','student')")

    cur.execute("INSERT OR IGNORE INTO students VALUES (1,'Rahul')")
    cur.execute("INSERT OR IGNORE INTO students VALUES (2,'Anita')")
    cur.execute("INSERT OR IGNORE INTO students VALUES (3,'Suresh')")

    con.commit()
    con.close()

# ---------- LOGIN ----------
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT role FROM users WHERE username=? AND password=?", (user,pwd))
        data = cur.fetchone()
        con.close()

        if data:
            session["role"] = data[0]
            return redirect("/teacher" if data[0]=="teacher" else "/student")
    return render_template("login.html")

# ---------- TEACHER ----------
@app.route("/teacher")
def teacher():
    if session.get("role") != "teacher":
        return redirect("/")
    return render_template("teacher_dashboard.html")

@app.route("/attendance", methods=["GET","POST"])
def attendance():
    if session.get("role") != "teacher":
        return redirect("/")

    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    if request.method == "POST":
        date = request.form["date"]
        absentees = request.form.getlist("absent")

        for s in students:
            status = "Absent" if str(s[0]) in absentees else "Present"
            cur.execute("INSERT INTO attendance VALUES (?,?,?)",(s[0],date,status))

        con.commit()
        con.close()
        return redirect("/teacher")

    return render_template("attendance.html", students=students)

# ---------- STUDENT ----------
@app.route("/student")
def student():
    if session.get("role") != "student":
        return redirect("/")

    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM attendance")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM attendance WHERE status='Present'")
    present = cur.fetchone()[0]

    percent = (present/total)*100 if total>0 else 0
    con.close()

    return render_template("student_dashboard.html", percent=percent)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)