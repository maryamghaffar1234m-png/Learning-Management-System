from flask import Blueprint, render_template, redirect, url_for

teacher_bp = Blueprint('teacher', __name__)

@teacher_bp.route('/teacher/dashboard')
def dashboard():
    teacher_info = {"name": "Maham", "department": "Software Engineering", "total_courses": 2, "total_students": 85}
    submissions = [
        {"student": "Musfirah (041)", "task": "SCM Plan Assignment", "course": "Software Construction"},
        {"student": "Ayesha (012)", "task": "ER Diagram Task", "course": "Database Systems"}
    ]
    return render_template('teacher/dashboard.html', teacher=teacher_info, submissions=submissions)

@teacher_bp.route('/teacher/courses')
def courses_page():
    courses = [
        {"title": "Software Construction", "students": 45, "status": "Active"},
        {"title": "Web Engineering", "students": 40, "status": "Active"}
    ]
    return render_template('teacher/courses.html', courses=courses)

@teacher_bp.route('/teacher/materials')
def materials_page():
    return render_template('teacher/materials.html')

@teacher_bp.route('/teacher/assignments')
def assignments_page():
    assignments = [
        {"title": "SCM Plan Assignment", "course": "Software Construction", "deadline": "Nov 25, 2026"},
        {"title": "ER Diagram Task", "course": "Database Systems", "deadline": "Nov 28, 2026"}
    ]
    return render_template('teacher/assignments.html', assignments=assignments)

@teacher_bp.route('/teacher/quizzes')
def quizzes_page():
    quizzes = [
        {"title": "Quiz 1: Basics of SCM", "course": "Software Construction", "questions": 10},
        {"title": "Quiz 1: Normalization", "course": "Database Systems", "questions": 15}
    ]
    return render_template('teacher/quizzes.html', quizzes=quizzes)

@teacher_bp.route('/teacher/grading')
def grading_page():
    submissions = [
        {"student": "Musfirah (041)", "task": "SCM Plan", "course": "SC", "date": "Today"},
        {"student": "Safa (048)", "task": "SQL Queries", "course": "DB", "date": "Yesterday"}
    ]
    return render_template('teacher/grading.html', submissions=submissions)


@teacher_bp.route('/teacher/action/<action_type>/<item_name>')
def mock_action(action_type, item_name):
    return render_template('teacher/action_success.html', action_type=action_type, item_name=item_name)