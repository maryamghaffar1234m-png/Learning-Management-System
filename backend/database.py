import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'lms.db')

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Users
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, password TEXT, role TEXT)''')
    # 2. Courses
    cursor.execute('''CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, description TEXT, teacher_id INTEGER)''')
    # 3. Enrollments
    cursor.execute('''CREATE TABLE IF NOT EXISTS enrollments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER, course_id INTEGER)''')
    # 4. Results (Grading ke liye)
    cursor.execute('''CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER, course_id INTEGER, assessment TEXT, marks_obtained INTEGER, total_marks INTEGER, feedback TEXT)''')
    # 5. Materials
    cursor.execute('''CREATE TABLE IF NOT EXISTS materials (
        id INTEGER PRIMARY KEY AUTOINCREMENT, course_id INTEGER, title TEXT, file_name TEXT)''')
    # 6. Assignments
    cursor.execute('''CREATE TABLE IF NOT EXISTS assignments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, course_id INTEGER, title TEXT, deadline TEXT, total_marks INTEGER)''')
    # 7. Quizzes
    cursor.execute('''CREATE TABLE IF NOT EXISTS quizzes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, course_id INTEGER, title TEXT, total_marks INTEGER)''')
    # 8. Submissions Table (Assignment submit karne ke liye)
    cursor.execute('''CREATE TABLE IF NOT EXISTS submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        assignment_id INTEGER, 
        student_id INTEGER, 
        file_name TEXT, 
        submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    # Default Users
    cursor.execute("SELECT * FROM users WHERE email = 'student@lms.com'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)", ("Musfira", "student@lms.com", generate_password_hash("123"), "student"))
        cursor.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)", ("Maham", "teacher@lms.com", generate_password_hash("123"), "teacher"))
    
    conn.commit()
    conn.close()
    print("Database Ready with all tables!")
    
    