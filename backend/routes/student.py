from flask import Blueprint, render_template, redirect, url_for

student_bp = Blueprint('student', __name__)

@student_bp.route('/student/dashboard')
def dashboard():
    student_info = {"name": "Musfira", "roll_no": "041", "enrolled_courses": 4, "pending_assignments": 2}
    courses = [{"title": "Software Construction", "instructor": "Mam Unzila"}, {"title": "Database Systems", "instructor": "Mam Fatima"}]
    return render_template('student/dashboard.html', student=student_info, courses=courses)

@student_bp.route('/student/courses')
def courses_page():
    courses = [
        {"title": "Software Construction", "instructor": "Mam Unzila", "code": "SC-201"},
        {"title": "Database Systems", "instructor": "Mam Fatima", "code": "DB-102"},
        {"title": "Web Engineering", "instructor": "Mam Ayesha", "code": "WE-301"}
    ]
    return render_template('student/courses.html', courses=courses)

@student_bp.route('/student/materials')
def materials_page():
    materials = [
        {"title": "SCM Plan Notes", "course": "Software Construction", "type": "PDF"},
        {"title": "ER Diagram Guide", "course": "Database Systems", "type": "Doc"}
    ]
    return render_template('student/materials.html', materials=materials)

@student_bp.route('/student/assignments')
def assignments_page():
    assignments = [
        {"title": "SCM Plan Assignment", "course": "Software Construction", "deadline": "Nov 25, 2026", "status": "Pending"},
        {"title": "SQL Queries Task", "course": "Database Systems", "deadline": "Nov 28, 2026", "status": "Pending"}
    ]
    return render_template('student/assignments.html', assignments=assignments)

@student_bp.route('/student/quizzes')
def quizzes_page():
    quizzes = [
        {"title": "Quiz 1: Basics of SCM", "course": "Software Construction", "questions": 10},
        {"title": "Quiz 1: Normalization", "course": "Database Systems", "questions": 15}
    ]
    return render_template('student/quizzes.html', quizzes=quizzes)

@student_bp.route('/student/results')
def results_page():
    results = [
        {"assessment": "Assignment 1 (SCM)", "marks": "18/20", "feedback": "Excellent work!"},
        {"assessment": "Quiz 1 (DB)", "marks": "15/15", "feedback": "Keep it up!"}
    ]
    return render_template('student/results.html', results=results)

# Naya Route: Har Button ke Action ke liye (Taake koi dead link na rahe)
@student_bp.route('/student/action/<action_type>/<item_name>')
def mock_action(action_type, item_name):
    return render_template('student/action_success.html', action_type=action_type, item_name=item_name)