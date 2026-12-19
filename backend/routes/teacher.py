import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from backend.database import get_connection

teacher_bp = Blueprint('teacher', __name__)

@teacher_bp.route('/teacher/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    courses = conn.execute('SELECT * FROM courses').fetchall()
    total_students = conn.execute('SELECT COUNT(DISTINCT student_id) FROM enrollments').fetchone()[0]
    conn.close()
    teacher_info = {"name": session['name'], "total_courses": len(courses), "total_students": total_students}
    return render_template('teacher/dashboard.html', teacher=teacher_info, courses=courses)

# --- MATERIALS ---
@teacher_bp.route('/teacher/materials', methods=['GET', 'POST'])
def materials_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        title = request.form.get('title')
        file = request.files.get('file')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            upload_folder = os.path.join('static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            file.save(os.path.join(upload_folder, filename))
            conn.execute('INSERT INTO materials (course_id, title, file_name) VALUES (?, ?, ?)', (course_id, title, filename))
            conn.commit()
            flash('Material Uploaded Successfully!', 'success')
        else:
            flash('Please choose a valid file.', 'error')
    courses = conn.execute('SELECT * FROM courses').fetchall()
    materials = conn.execute('''
        SELECT materials.*, courses.title as course_title
        FROM materials JOIN courses ON materials.course_id = courses.id
    ''').fetchall()
    conn.close()
    return render_template('teacher/materials.html', courses=courses, materials=materials)

@teacher_bp.route('/teacher/materials/delete/<int:id>', methods=['POST'])
def delete_material(id):
    conn = get_connection()
    mat = conn.execute('SELECT file_name FROM materials WHERE id = ?', (id,)).fetchone()
    if mat:
        file_path = os.path.join('static', 'uploads', mat['file_name'])
        if os.path.exists(file_path):
            os.remove(file_path)
        conn.execute('DELETE FROM materials WHERE id = ?', (id,))
        conn.commit()
        flash('Material Deleted Successfully!', 'success')
    conn.close()
    return redirect(url_for('teacher.materials_page'))

# --- ASSIGNMENTS ---
@teacher_bp.route('/teacher/assignments', methods=['GET', 'POST'])
def assignments_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        title = request.form.get('title', '').strip()
        deadline = request.form.get('deadline')
        total_marks = request.form.get('total_marks')

        if not course_id or len(title) < 3 or not deadline or not total_marks or float(total_marks) <= 0:
            flash('Please fill all assignment fields with valid values.', 'error')
            conn.close()
            return redirect(url_for('teacher.assignments_page'))

        conn.execute('INSERT INTO assignments (course_id, title, deadline, total_marks) VALUES (?, ?, ?, ?)',
                     (course_id, title, deadline, total_marks))
        conn.commit()
        flash('Assignment Created Successfully!', 'success')

    courses = conn.execute('SELECT * FROM courses').fetchall()
    assignments = conn.execute('''
        SELECT assignments.*, courses.title as course_title
        FROM assignments JOIN courses ON assignments.course_id = courses.id
    ''').fetchall()
    conn.close()
    return render_template('teacher/assignments.html', courses=courses, assignments=assignments)

@teacher_bp.route('/teacher/assignments/edit/<int:id>', methods=['GET', 'POST'])
def edit_assignment(id):
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        title = request.form.get('title', '').strip()
        deadline = request.form.get('deadline')
        total_marks = request.form.get('total_marks')

        if not course_id or len(title) < 3 or not deadline or not total_marks or float(total_marks) <= 0:
            flash('Please fill all assignment fields with valid values.', 'error')
            conn.close()
            return redirect(url_for('teacher.edit_assignment', id=id))

        conn.execute('''
            UPDATE assignments SET course_id = ?, title = ?, deadline = ?, total_marks = ?
            WHERE id = ?
        ''', (course_id, title, deadline, total_marks, id))
        conn.commit()
        conn.close()
        flash('Assignment Updated Successfully!', 'success')
        return redirect(url_for('teacher.assignments_page'))

    assignment = conn.execute('SELECT * FROM assignments WHERE id = ?', (id,)).fetchone()
    courses = conn.execute('SELECT * FROM courses').fetchall()
    conn.close()
    if not assignment:
        flash('Assignment not found.', 'error')
        return redirect(url_for('teacher.assignments_page'))
    return render_template('teacher/edit_assignment.html', assignment=assignment, courses=courses)

@teacher_bp.route('/teacher/assignments/delete/<int:id>', methods=['POST'])
def delete_assignment(id):
    conn = get_connection()
    conn.execute('DELETE FROM assignments WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Assignment Deleted Successfully!', 'success')
    return redirect(url_for('teacher.assignments_page'))

# --- QUIZZES (Backend route retained, UI se button hata denge) ---
@teacher_bp.route('/teacher/quizzes', methods=['GET', 'POST'])
def quizzes_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        title = request.form.get('title')
        total_marks = request.form.get('total_marks')
        conn.execute('INSERT INTO quizzes (course_id, title, total_marks) VALUES (?, ?, ?)',
                     (course_id, title, total_marks))
        conn.commit()
        flash('Quiz Created!', 'success')
    courses = conn.execute('SELECT * FROM courses').fetchall()
    quizzes = conn.execute('''
        SELECT quizzes.*, courses.title as course_title
        FROM quizzes JOIN courses ON quizzes.course_id = courses.id
    ''').fetchall()
    conn.close()
    return render_template('teacher/quizzes.html', courses=courses, quizzes=quizzes)

@teacher_bp.route('/teacher/quizzes/delete/<int:id>', methods=['POST'])
def delete_quiz(id):
    conn = get_connection()
    conn.execute('DELETE FROM quizzes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Quiz Deleted!', 'success')
    return redirect(url_for('teacher.quizzes_page'))

# --- GRADING ---
@teacher_bp.route('/teacher/grading', methods=['GET', 'POST'])
def grading_page():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()

    if request.method == 'POST':
        student_course = request.form.get('student_course', '')
        assessment = request.form.get('assessment', '').strip()
        marks = request.form.get('marks')
        total = request.form.get('total')
        feedback = request.form.get('feedback', '').strip()

        if '_' not in student_course or not assessment or marks == '' or total == '':
            flash('Please fill in all grading fields properly.', 'error')
            conn.close()
            return redirect(url_for('teacher.grading_page'))

        try:
            student_id, course_id = student_course.split('_', 1)
            marks_val = float(marks)
            total_val = float(total)
            if total_val <= 0 or marks_val < 0:
                raise ValueError
        except ValueError:
            flash('Marks and Total must be valid positive numbers.', 'error')
            conn.close()
            return redirect(url_for('teacher.grading_page'))

        existing = conn.execute(
            'SELECT id FROM results WHERE student_id = ? AND course_id = ? AND assessment = ?',
            (student_id, course_id, assessment)
        ).fetchone()

        if existing:
            conn.execute('''
                UPDATE results SET marks_obtained = ?, total_marks = ?, feedback = ?
                WHERE id = ?
            ''', (marks_val, total_val, feedback, existing['id']))
            flash('Result updated successfully!', 'success')
        else:
            conn.execute('''
                INSERT INTO results (student_id, course_id, assessment, marks_obtained, total_marks, feedback)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (student_id, course_id, assessment, marks_val, total_val, feedback))
            flash('Result uploaded successfully!', 'success')

        conn.commit()
        conn.close()
        return redirect(url_for('teacher.grading_page'))

    students = conn.execute('''
        SELECT users.id, users.name, courses.title as course_title, courses.id as course_id
        FROM enrollments
        JOIN users ON enrollments.student_id = users.id
        JOIN courses ON enrollments.course_id = courses.id
    ''').fetchall()

    submissions = conn.execute('''
        SELECT submissions.*, users.name as student_name, assignments.title as assignment_title
        FROM submissions
        JOIN users ON submissions.student_id = users.id
        JOIN assignments ON submissions.assignment_id = assignments.id
    ''').fetchall()

    results = conn.execute('''
        SELECT results.*, users.name as student_name, courses.title as course_title
        FROM results
        JOIN users ON results.student_id = users.id
        JOIN courses ON results.course_id = courses.id
        ORDER BY results.id DESC
    ''').fetchall()

    conn.close()
    return render_template('teacher/grading.html', students=students, submissions=submissions, results=results)

@teacher_bp.route('/teacher/grading/edit/<int:id>', methods=['GET', 'POST'])
def edit_result(id):
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        assessment = request.form.get('assessment', '').strip()
        marks = request.form.get('marks')
        total = request.form.get('total')
        feedback = request.form.get('feedback', '').strip()
        try:
            marks_val = float(marks)
            total_val = float(total)
            conn.execute('''
                UPDATE results SET assessment = ?, marks_obtained = ?, total_marks = ?, feedback = ?
                WHERE id = ?
            ''', (assessment, marks_val, total_val, feedback, id))
            conn.commit()
            flash('Result updated successfully!', 'success')
        except ValueError:
            flash('Invalid marks entered.', 'error')
        conn.close()
        return redirect(url_for('teacher.grading_page'))

    result = conn.execute('SELECT * FROM results WHERE id = ?', (id,)).fetchone()
    conn.close()
    if not result:
        flash('Result not found.', 'error')
        return redirect(url_for('teacher.grading_page'))
    return render_template('teacher/edit_result.html', result=result)

@teacher_bp.route('/teacher/grading/delete/<int:id>', methods=['POST'])
def delete_result(id):
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    conn.execute('DELETE FROM results WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Result deleted successfully!', 'success')
    return redirect(url_for('teacher.grading_page'))
