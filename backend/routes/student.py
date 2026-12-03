from flask import Blueprint, render_template, session, redirect, url_for, flash
from backend.database import get_connection

student_bp = Blueprint('student', __name__)

@student_bp.route('/student/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    student_id = session['user_id']
    conn = get_connection()
    
    courses = conn.execute('''SELECT courses.* FROM enrollments JOIN courses ON enrollments.course_id = courses.id WHERE enrollments.student_id = ?''', (student_id,)).fetchall()
    assignments = conn.execute('''SELECT assignments.*, courses.title as course_title FROM enrollments JOIN assignments ON enrollments.course_id = assignments.course_id JOIN courses ON assignments.course_id = courses.id WHERE enrollments.student_id = ?''', (student_id,)).fetchall()
    materials = conn.execute('''SELECT materials.*, courses.title as course_title FROM enrollments JOIN materials ON enrollments.course_id = materials.course_id JOIN courses ON materials.course_id = courses.id WHERE enrollments.student_id = ?''', (student_id,)).fetchall()
    
    # NAYA: Results fetch karein
    results = conn.execute('''SELECT results.*, courses.title as course_name FROM results JOIN courses ON results.course_id = courses.id WHERE results.student_id = ?''', (student_id,)).fetchall()
    
    student_info = {"name": session['name'], "enrolled_courses": len(courses), "pending_assignments": len(assignments)}
    conn.close()
    return render_template('student/dashboard.html', student=student_info, assignments=assignments, materials=materials, results=results)

# Naya Route: Saare available courses dikhane ke liye (Taake enroll kar sakein)
@student_bp.route('/student/courses')
def courses_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    courses = conn.execute('''SELECT courses.*, users.name as teacher_name FROM courses JOIN users ON courses.teacher_id = users.id''').fetchall()
    conn.close()
    return render_template('student/courses.html', courses=courses)

# Enroll Route
@student_bp.route('/student/enroll/<int:course_id>', methods=['POST'])
def enroll_course(course_id):
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    student_id = session['user_id']
    conn = get_connection()
    existing = conn.execute('SELECT * FROM enrollments WHERE student_id = ? AND course_id = ?', (student_id, course_id)).fetchone()
    if not existing:
        conn.execute('INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)', (student_id, course_id))
        conn.commit()
    conn.close()
    return redirect(url_for('student.courses_page'))

# Materials Page (404 Fix)
@student_bp.route('/student/materials')
def materials_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    student_id = session['user_id']
    conn = get_connection()
    materials = conn.execute('''SELECT materials.*, courses.title as course_title FROM enrollments JOIN materials ON enrollments.course_id = materials.course_id JOIN courses ON materials.course_id = courses.id WHERE enrollments.student_id = ?''', (student_id,)).fetchall()
    conn.close()
    return render_template('student/materials.html', materials=materials)

# Assignments Page (404 Fix)
@student_bp.route('/student/assignments')
def assignments_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    student_id = session['user_id']
    conn = get_connection()
    assignments = conn.execute('''SELECT assignments.*, courses.title as course_title FROM enrollments JOIN assignments ON enrollments.course_id = assignments.course_id JOIN courses ON assignments.course_id = courses.id WHERE enrollments.student_id = ?''', (student_id,)).fetchall()
    conn.close()
    return render_template('student/assignments.html', assignments=assignments)

# Quizzes Page (404 Fix)
@student_bp.route('/student/quizzes')
def quizzes_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    student_id = session['user_id']
    conn = get_connection()
    quizzes = conn.execute('''SELECT quizzes.*, courses.title as course_title FROM enrollments JOIN quizzes ON enrollments.course_id = quizzes.course_id JOIN courses ON quizzes.course_id = courses.id WHERE enrollments.student_id = ?''', (student_id,)).fetchall()
    conn.close()
    return render_template('student/quizzes.html', quizzes=quizzes)

