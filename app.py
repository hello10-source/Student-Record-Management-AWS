import os
import csv
import io
import sqlite3

from functools import wraps
from flask import (
    Flask, request, jsonify, session,
    render_template, send_file
)
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# AWS S3 integration
from cloud_storage import upload_backup

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv(
    "SECRET_KEY",
    "kartik-local-demo-secret"
)

DATABASE = os.getenv("DATABASE", "students.db")


# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_db():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


# ==================================================
# INITIALIZE DATABASE
# ==================================================

def init_db():

    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            student_id INTEGER

        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            course TEXT NOT NULL,
            email TEXT,
            marks REAL DEFAULT 0,
            attendance REAL DEFAULT 0

        )
    """)

    # Demo accounts
    demo_users = [

        ("admin", "admin123", "admin"),

        ("faculty", "faculty123", "faculty"),

        ("student1", "student123", "student")

    ]

    for username, password, role in demo_users:

        conn.execute("""
            INSERT OR IGNORE INTO users
            (username, password, role)
            VALUES (?, ?, ?)
        """, (
            username,
            generate_password_hash(password),
            role
        ))

    # Synthetic student records
    demo_students = [

        (
            "101",
            "Aarav Sharma",
            "Computer Science",
            "aarav@example.com",
            85,
            92
        ),

        (
            "102",
            "Priya Patel",
            "Information Technology",
            "priya@example.com",
            90,
            95
        ),

        (
            "103",
            "Rahul Verma",
            "Computer Science",
            "rahul@example.com",
            78,
            88
        )

    ]

    for record in demo_students:

        conn.execute("""
            INSERT OR IGNORE INTO students
            (roll_no, name, course, email, marks, attendance)
            VALUES (?, ?, ?, ?, ?, ?)
        """, record)

    # Link student1 account to roll number 101
    student = conn.execute("""
        SELECT id
        FROM students
        WHERE roll_no = '101'
    """).fetchone()

    if student:

        conn.execute("""
            UPDATE users
            SET student_id = ?
            WHERE username = 'student1'
        """, (student["id"],))

    conn.commit()
    conn.close()


# ==================================================
# AUTHENTICATION DECORATORS
# ==================================================

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:

            return jsonify({
                "error": "Please log in"
            }), 401

        return function(*args, **kwargs)

    return wrapper


def role_required(*roles):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            if "user_id" not in session:

                return jsonify({
                    "error": "Please log in"
                }), 401

            if session.get("role") not in roles:

                return jsonify({
                    "error": "Access denied"
                }), 403

            return function(*args, **kwargs)

        return wrapper

    return decorator


# ==================================================
# HOME PAGE
# ==================================================

@app.route("/")
def home():

    if "user_id" in session:

        return render_template("dashboard.html")

    return render_template("login.html")


# ==================================================
# LOGIN
# ==================================================

@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    username = data.get("username", "").strip()
    password = data.get("password", "")

    conn = get_db()

    user = conn.execute("""
        SELECT *
        FROM users
        WHERE username = ?
    """, (username,)).fetchone()

    conn.close()

    if user and check_password_hash(user["password"], password):

        session.clear()

        session["user_id"] = user["id"]
        session["username"] = user["username"]
        session["role"] = user["role"]
        session["student_id"] = user["student_id"]

        return jsonify({

            "message": "Login successful",
            "role": user["role"],
            "username": user["username"]

        })

    return jsonify({
        "error": "Invalid username or password"
    }), 401


# ==================================================
# LOGOUT
# ==================================================

@app.route("/api/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    return jsonify({
        "message": "Logged out successfully"
    })


# ==================================================
# CURRENT USER
# ==================================================

@app.route("/api/me")
@login_required
def me():

    return jsonify({

        "username": session["username"],
        "role": session["role"]

    })


# ==================================================
# GET STUDENT RECORDS
# ==================================================

@app.route("/api/students", methods=["GET"])
@login_required
def get_students():

    conn = get_db()

    # Students can only view their own record
    if session["role"] == "student":

        students = conn.execute("""
            SELECT *
            FROM students
            WHERE id = ?
        """, (
            session["student_id"],
        )).fetchall()

    else:

        search = request.args.get(
            "search",
            ""
        ).strip()

        students = conn.execute("""
            SELECT *
            FROM students
            WHERE roll_no LIKE ?
               OR name LIKE ?
               OR course LIKE ?
            ORDER BY roll_no
        """, (
            f"%{search}%",
            f"%{search}%",
            f"%{search}%"
        )).fetchall()

    conn.close()

    return jsonify([
        dict(row) for row in students
    ])


# ==================================================
# ADD STUDENT
# ==================================================

@app.route("/api/students", methods=["POST"])
@role_required("admin")
def add_student():

    data = request.get_json(silent=True) or {}

    required = [
        "roll_no",
        "name",
        "course"
    ]

    if any(
        not str(data.get(key, "")).strip()
        for key in required
    ):

        return jsonify({
            "error": "Roll number, name and course are required"
        }), 400

    conn = get_db()

    try:

        conn.execute("""
            INSERT INTO students
            (roll_no, name, course, email, marks, attendance)
            VALUES (?, ?, ?, ?, 0, 0)
        """, (
            data["roll_no"].strip(),
            data["name"].strip(),
            data["course"].strip(),
            data.get("email", "").strip()
        ))

        conn.commit()

        return jsonify({
            "message": "Student added successfully"
        }), 201

    except sqlite3.IntegrityError:

        return jsonify({
            "error": "Roll number already exists"
        }), 409

    finally:

        conn.close()


# ==================================================
# EDIT STUDENT
# ==================================================

@app.route("/api/students/<int:student_id>", methods=["PUT"])
@role_required("admin")
def edit_student(student_id):

    data = request.get_json(silent=True) or {}

    required = [
        "roll_no",
        "name",
        "course"
    ]

    if any(
        not str(data.get(key, "")).strip()
        for key in required
    ):

        return jsonify({
            "error": "Required fields are missing"
        }), 400

    conn = get_db()

    try:

        result = conn.execute("""
            UPDATE students

            SET roll_no = ?,
                name = ?,
                course = ?,
                email = ?

            WHERE id = ?
        """, (
            data["roll_no"].strip(),
            data["name"].strip(),
            data["course"].strip(),
            data.get("email", "").strip(),
            student_id
        ))

        conn.commit()

        if result.rowcount == 0:

            return jsonify({
                "error": "Student not found"
            }), 404

        return jsonify({
            "message": "Student updated successfully"
        })

    except sqlite3.IntegrityError:

        return jsonify({
            "error": "Roll number already exists"
        }), 409

    finally:

        conn.close()


# ==================================================
# DELETE STUDENT
# ==================================================

@app.route("/api/students/<int:student_id>", methods=["DELETE"])
@role_required("admin")
def delete_student(student_id):

    conn = get_db()

    result = conn.execute("""
        DELETE FROM students
        WHERE id = ?
    """, (student_id,))

    conn.commit()
    conn.close()

    if result.rowcount == 0:

        return jsonify({
            "error": "Student not found"
        }), 404

    return jsonify({
        "message": "Student deleted successfully"
    })


# ==================================================
# UPDATE MARKS AND ATTENDANCE
# ==================================================

@app.route("/api/students/<int:student_id>/academic", methods=["PUT"])
@role_required("admin", "faculty")
def update_academic(student_id):

    data = request.get_json(silent=True) or {}

    try:

        marks = float(data["marks"])
        attendance = float(data["attendance"])

        if not (
            0 <= marks <= 100
            and 0 <= attendance <= 100
        ):

            return jsonify({
                "error": "Marks and attendance must be between 0 and 100"
            }), 400

    except (KeyError, ValueError, TypeError):

        return jsonify({
            "error": "Enter valid marks and attendance"
        }), 400

    conn = get_db()

    result = conn.execute("""
        UPDATE students

        SET marks = ?,
            attendance = ?

        WHERE id = ?
    """, (
        marks,
        attendance,
        student_id
    ))

    conn.commit()
    conn.close()

    if result.rowcount == 0:

        return jsonify({
            "error": "Student not found"
        }), 404

    return jsonify({
        "message": "Academic details updated successfully"
    })


# ==================================================
# EXPORT STUDENT RECORDS AS CSV
# ==================================================

@app.route("/api/export")
@role_required("admin", "faculty")
def export_csv():

    conn = get_db()

    students = conn.execute("""
        SELECT *
        FROM students
        ORDER BY roll_no
    """).fetchall()

    conn.close()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Roll Number",
        "Name",
        "Course",
        "Email",
        "Marks",
        "Attendance"
    ])

    for student in students:

        writer.writerow([
            student["roll_no"],
            student["name"],
            student["course"],
            student["email"],
            student["marks"],
            student["attendance"]
        ])

    output.seek(0)

    return send_file(

        io.BytesIO(
            output.getvalue().encode("utf-8")
        ),

        mimetype="text/csv",

        as_attachment=True,

        download_name="student_records.csv"

    )


# ==================================================
# AWS S3 BACKUP USING FLOCI
# ==================================================

@app.route("/api/backup", methods=["POST"])
@role_required("admin", "faculty")
def backup_to_s3():

    try:

        # Connect to database
        conn = get_db()

        # Fetch student records
        students = conn.execute("""
            SELECT
                roll_no,
                name,
                course,
                email,
                marks,
                attendance

            FROM students

            ORDER BY roll_no
        """).fetchall()

        conn.close()

        # Create CSV content
        output = io.StringIO()

        writer = csv.writer(output)

        writer.writerow([
            "Roll Number",
            "Name",
            "Course",
            "Email",
            "Marks",
            "Attendance"
        ])

        for student in students:

            writer.writerow([
                student["roll_no"],
                student["name"],
                student["course"],
                student["email"],
                student["marks"],
                student["attendance"]
            ])

        # Convert CSV into bytes
        file_content = output.getvalue().encode("utf-8")

        # Upload to Floci S3
        result = upload_backup(file_content)

        return jsonify({

            "message": result,

            "filename": "student_records_backup.csv",

            "records": len(students)

        }), 200

    except Exception as error:

        print("S3 BACKUP ERROR:", str(error))

        return jsonify({

            "error": str(error)

        }), 500


# ==================================================
# START APPLICATION
# ==================================================

init_db()


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True
    )