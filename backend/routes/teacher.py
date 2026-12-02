import os 
from werkzeug.utils import secure_filename 
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from backend.database import get_connection

teacher_bp = Blueprint('teacher', __name__)

@teacher_bp.route('/teacher/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    teacher_id = session['user_id']
    conn = get_connection()
    
    courses = conn.execute('SELECT * FROM courses WHERE teacher_id = ?', (teacher_id,)).fetchall()
    # Asli students count
    total_students = conn.execute('''SELECT COUNT(DISTINCT student_id) FROM enrollments 
        JOIN courses ON enrollments.course_id = courses.id WHERE courses.teacher_id = ?''', (teacher_id,)).fetchone()[0]
    conn.close()
    
    teacher_info = {"name": session['name'], "department": "Software Engineering", "total_courses": len(courses), "total_students": total_students}
    return render_template('teacher/dashboard.html', teacher=teacher_info, courses=courses)

# Upload Material


@teacher_bp.route('/teacher/materials', methods=['GET', 'POST'])
def materials_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        title = request.form.get('title')
        file = request.files['file']
        
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            
            # File save karne ka pakka rasta
            upload_folder = os.path.join('static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True) # Agar folder nahi hai to bana dega
            file_path = os.path.join(upload_folder, filename)
            
            file.save(file_path)
            
            conn.execute('INSERT INTO materials (course_id, title, file_name) VALUES (?, ?, ?)', 
                         (course_id, title, filename))
            conn.commit()
            flash('Material Uploaded Successfully!', 'success')
    
    courses = conn.execute('SELECT * FROM courses WHERE teacher_id = ?', (session['user_id'],)).fetchall()
    materials = conn.execute('''SELECT materials.*, courses.title as course_title 
        FROM materials JOIN courses ON materials.course_id = courses.id 
        WHERE courses.teacher_id = ?''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('teacher/materials.html', courses=courses, materials=materials)

# NAYA ROUTE: Material Delete Karne Ke Liye
@teacher_bp.route('/teacher/materials/delete/<int:id>', methods=['POST'])
def delete_material(id):
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    
    # Pehle database se file ka naam nikalein
    material = conn.execute('SELECT file_name FROM materials WHERE id = ?', (id,)).fetchone()
    
    if material:
        # Computer se file delete karein
        file_path = os.path.join('static', 'uploads', material['file_name'])
        if os.path.exists(file_path):
            os.remove(file_path)
            
        # Database se record delete karein
        conn.execute('DELETE FROM materials WHERE id = ?', (id,))
        conn.commit()
        flash('Material Deleted Successfully!', 'success')
        
    conn.close()
    return redirect(url_for('teacher.materials_page'))

# Create Assignment
@teacher_bp.route('/teacher/assignments', methods=['GET', 'POST'])
def assignments_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        title = request.form.get('title')
        deadline = request.form.get('deadline')
        total_marks = request.form.get('total_marks')
        conn.execute('INSERT INTO assignments (course_id, title, deadline, total_marks) VALUES (?, ?, ?, ?)', (course_id, title, deadline, total_marks))
        conn.commit()
        flash('Assignment Created!', 'success')
    
    courses = conn.execute('SELECT * FROM courses WHERE teacher_id = ?', (session['user_id'],)).fetchall()
    assignments = conn.execute('SELECT assignments.*, courses.title as course_title FROM assignments JOIN courses ON assignments.course_id = courses.id WHERE courses.teacher_id = ?', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('teacher/assignments.html', courses=courses, assignments=assignments)

# Create Quiz
@teacher_bp.route('/teacher/quizzes', methods=['GET', 'POST'])
def quizzes_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        title = request.form.get('title')
        total_marks = request.form.get('total_marks')
        conn.execute('INSERT INTO quizzes (course_id, title, total_marks) VALUES (?, ?, ?)', (course_id, title, total_marks))
        conn.commit()
        flash('Quiz Created!', 'success')
        
    courses = conn.execute('SELECT * FROM courses WHERE teacher_id = ?', (session['user_id'],)).fetchall()
    quizzes = conn.execute('SELECT quizzes.*, courses.title as course_title FROM quizzes JOIN courses ON quizzes.course_id = courses.id WHERE courses.teacher_id = ?', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('teacher/quizzes.html', courses=courses, quizzes=quizzes)

# Grading Page
@teacher_bp.route('/teacher/grading', methods=['GET', 'POST'])
def grading_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        course_id = request.form.get('course_id')
        assessment = request.form.get('assessment')
        marks = request.form.get('marks')
        total = request.form.get('total')
        feedback = request.form.get('feedback')
        conn.execute('INSERT INTO results (student_id, course_id, assessment, marks_obtained, total_marks, feedback) VALUES (?, ?, ?, ?, ?, ?)', (student_id, course_id, assessment, marks, total, feedback))
        conn.commit()
        flash('Marks Graded Successfully!', 'success')
        
    students = conn.execute('''SELECT users.id, users.name, courses.title as course_title, courses.id as course_id FROM enrollments 
        JOIN users ON enrollments.student_id = users.id JOIN courses ON enrollments.course_id = courses.id WHERE courses.teacher_id = ?''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('teacher/grading.html', students=students)
