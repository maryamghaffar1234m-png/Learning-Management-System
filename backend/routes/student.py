from flask import Blueprint, render_template, session, redirect, url_for
from backend.database import get_connection

student_bp = Blueprint('student', __name__)

@student_bp.route('/student/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    student_id = session['user_id']
    conn = get_connection()
    
    # ASLI DATABASE SE COURSES
    courses = conn.execute('''
        SELECT courses.*, users.name as teacher_name 
        FROM enrollments JOIN courses ON enrollments.course_id = courses.id
        JOIN users ON courses.teacher_id = users.id WHERE enrollments.student_id = ?
    ''', (student_id,)).fetchall()
    
    student_info = {"name": session['name'], "enrolled_courses": len(courses), "pending_assignments": 2}
    conn.close()
    return render_template('student/dashboard.html', student=student_info, courses=courses)

# Button Routes (Taake 404 na aaye)
@student_bp.route('/student/courses')
def courses_page(): return render_template('student/courses.html')
@student_bp.route('/student/materials')
def materials_page(): return render_template('student/materials.html')
@student_bp.route('/student/assignments')
def assignments_page(): return render_template('student/assignments.html')
@student_bp.route('/student/quizzes')
def quizzes_page(): return render_template('student/quizzes.html')
@student_bp.route('/student/results')
def results_page(): return render_template('student/results.html')

@student_bp.route('/student/action/<action_type>/<item_name>')
def mock_action(action_type, item_name):
    return render_template('student/action_success.html', action_type=action_type, item_name=item_name)
