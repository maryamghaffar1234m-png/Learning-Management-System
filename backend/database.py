import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'lms.db')

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Enable Foreign Keys (AHEM)
    conn.execute("PRAGMA foreign_keys = ON") 
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Users
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, password TEXT, role TEXT)''')
    
    # 2. Courses (Foreign Key to Users)
    cursor.execute('''CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, description TEXT, 
        teacher_id INTEGER, FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE)''')
    
    # 3. Enrollments (Foreign Keys to Users and Courses)
    cursor.execute('''CREATE TABLE IF NOT EXISTS enrollments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER, course_id INTEGER,
        FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE)''')
    
    # 4. Results (Foreign Keys to Users and Courses)
    cursor.execute('''CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER, course_id INTEGER, assessment TEXT, marks_obtained INTEGER, total_marks INTEGER, feedback TEXT,
        FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE)''')
    
    # 5. Materials (Foreign Key to Courses)
    cursor.execute('''CREATE TABLE IF NOT EXISTS materials (
        id INTEGER PRIMARY KEY AUTOINCREMENT, course_id INTEGER, title TEXT, file_name TEXT,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE)''')
    
    # 6. Assignments (Foreign Key to Courses)
    cursor.execute('''CREATE TABLE IF NOT EXISTS assignments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, course_id INTEGER, title TEXT, deadline TEXT, total_marks INTEGER,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE)''')
    
    # 7. Quizzes
    cursor.execute('''CREATE TABLE IF NOT EXISTS quizzes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, course_id INTEGER, title TEXT, total_marks INTEGER,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE)''')
    
    # 8. Submissions (Foreign Keys to Assignments and Users)
    cursor.execute('''CREATE TABLE IF NOT EXISTS submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, assignment_id INTEGER, student_id INTEGER, file_name TEXT, submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (assignment_id) REFERENCES assignments(id) ON DELETE CASCADE,
        FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE)''')
    
    # Default Users
    cursor.execute("SELECT * FROM users WHERE email = 'student@lms.com'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)", ("Musfira", "student@lms.com", generate_password_hash("123"), "student"))
        cursor.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)", ("Maham", "teacher@lms.com", generate_password_hash("123"), "teacher"))
    
    conn.commit()
    conn.close()
    print("Database Ready with Foreign Keys enabled!")
    