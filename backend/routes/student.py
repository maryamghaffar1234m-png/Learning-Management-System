import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from backend.database import get_connection

student_bp = Blueprint('student', __name__)

@student_bp.route('/student/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    student_id = session['user_id']
    conn = get_connection()

    # 1. Enrolled courses
    courses = conn.execute('''
        SELECT courses.* FROM enrollments
        JOIN courses ON enrollments.course_id = courses.id
        WHERE enrollments.student_id = ?
    ''', (student_id,)).fetchall()

    # 2. Assignments with submission status
    assignments = conn.execute('''
        SELECT assignments.*, courses.title as course_title,
               submissions.id as submission_id
        FROM enrollments
        JOIN assignments ON enrollments.course_id = assignments.course_id
        JOIN courses ON assignments.course_id = courses.id
        LEFT JOIN submissions ON submissions.assignment_id = assignments.id
             AND submissions.student_id = ?
        WHERE enrollments.student_id = ?
    ''', (student_id, student_id)).fetchall()

    # 3. Materials for enrolled courses
    materials = conn.execute('''
        SELECT materials.*, courses.title as course_title
        FROM enrollments
        JOIN materials ON enrollments.course_id = materials.course_id
        JOIN courses ON materials.course_id = courses.id
        WHERE enrollments.student_id = ?
    ''', (student_id,)).fetchall()

    # 4. Results
    results = conn.execute('''
        SELECT results.*, courses.title as course_name
        FROM results
        JOIN courses ON results.course_id = courses.id
        WHERE results.student_id = ?
    ''', (student_id,)).fetchall()

    pending = len([a for a in assignments if not a['submission_id']])
    student_info = {
        "name": session['name'],
        "enrolled_courses": len(courses),
        "pending_assignments": pending
    }

    conn.close()
    return render_template(
        'student/dashboard.html',
        student=student_info,
        assignments=assignments,
        materials=materials,
        results=results
    )


@student_bp.route('/student/courses')
def courses_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    student_id = session['user_id']
    conn = get_connection()

    courses = conn.execute('''
        SELECT courses.*, users.name as teacher_name,
               CASE WHEN enrollments.id IS NOT NULL THEN 1 ELSE 0 END as is_enrolled
        FROM courses
        LEFT JOIN users ON courses.teacher_id = users.id
        LEFT JOIN enrollments ON enrollments.course_id = courses.id
             AND enrollments.student_id = ?
    ''', (student_id,)).fetchall()

    conn.close()
    return render_template('student/courses.html', courses=courses)


@student_bp.route('/student/enroll/<int:course_id>', methods=['POST'])
def enroll_course(course_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    student_id = session['user_id']
    conn = get_connection()

    existing = conn.execute(
        'SELECT * FROM enrollments WHERE student_id = ? AND course_id = ?',
        (student_id, course_id)
    ).fetchone()

    if existing:
        flash('You are already enrolled in this course.', 'error')
    else:
        conn.execute(
            'INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)',
            (student_id, course_id)
        )
        conn.commit()
        flash('Successfully enrolled in the course!', 'success')

    conn.close()
    return redirect(url_for('student.courses_page'))


@student_bp.route('/student/materials')
def materials_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    student_id = session['user_id']
    conn = get_connection()

    materials = conn.execute('''
        SELECT materials.*, courses.title as course_title
        FROM enrollments
        JOIN materials ON enrollments.course_id = materials.course_id
        JOIN courses ON materials.course_id = courses.id
        WHERE enrollments.student_id = ?
    ''', (student_id,)).fetchall()

    conn.close()
    return render_template('student/materials.html', materials=materials)


@student_bp.route('/student/assignments')
def assignments_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    student_id = session['user_id']
    conn = get_connection()

    assignments = conn.execute('''
        SELECT assignments.*, courses.title as course_title,
               submissions.id as submission_id
        FROM enrollments
        JOIN assignments ON enrollments.course_id = assignments.course_id
        JOIN courses ON assignments.course_id = courses.id
        LEFT JOIN submissions ON submissions.assignment_id = assignments.id
             AND submissions.student_id = ?
        WHERE enrollments.student_id = ?
    ''', (student_id, student_id)).fetchall()

    conn.close()
    return render_template('student/assignments.html', assignments=assignments)


@student_bp.route('/student/assignments/submit/<int:id>', methods=['POST'])
def submit_assignment(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    student_id = session['user_id']
    file = request.files.get('file')

    conn = get_connection()

    # Prevent duplicate submission
    existing = conn.execute(
        'SELECT * FROM submissions WHERE assignment_id = ? AND student_id = ?',
        (id, student_id)
    ).fetchone()

    if existing:
        conn.close()
        flash('You have already submitted this assignment.', 'error')
        return redirect(url_for('student.assignments_page'))

    if file and file.filename != '':
        filename = secure_filename(f"Student{student_id}_Assign{id}_{file.filename}")
        upload_folder = os.path.join('static', 'submissions')
        os.makedirs(upload_folder, exist_ok=True)
        file.save(os.path.join(upload_folder, filename))

        conn.execute(
            'INSERT INTO submissions (assignment_id, student_id, file_name) VALUES (?, ?, ?)',
            (id, student_id, filename)
        )
        conn.commit()
        conn.close()
        flash('Assignment File Submitted Successfully!', 'success')
    else:
        conn.close()
        flash('Please select a file before submitting.', 'error')

    return redirect(url_for('student.assignments_page'))
