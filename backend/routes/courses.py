from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from backend.database import get_connection

course_bp = Blueprint('courses', __name__)

@course_bp.route('/courses')
def list_courses():
    conn = get_connection()
    courses = conn.execute('''
        SELECT courses.*, users.name as teacher_name 
        FROM courses LEFT JOIN users ON courses.teacher_id = users.id
    ''').fetchall()
    conn.close()
    return render_template('courses/list.html', courses=courses)

@course_bp.route('/courses/create', methods=['GET', 'POST'])
def create_course():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        teacher_id = session.get('user_id')

        if len(title) < 3 or len(description) < 5:
            flash('Course title (min 3 chars) and description (min 5 chars) are required.', 'error')
            return render_template('courses/create.html')

        conn = get_connection()
        conn.execute('INSERT INTO courses (title, description, teacher_id) VALUES (?, ?, ?)',
                     (title, description, teacher_id))
        conn.commit()
        conn.close()
        flash('Course created successfully!', 'success')
        return redirect(url_for('courses.list_courses'))
    return render_template('courses/create.html')

@course_bp.route('/courses/edit/<int:id>', methods=['GET', 'POST'])
def edit_course(id):
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        if len(title) < 3 or len(description) < 5:
            flash('Course title (min 3 chars) and description (min 5 chars) are required.', 'error')
            conn.close()
            return redirect(url_for('courses.edit_course', id=id))

        conn.execute('UPDATE courses SET title=?, description=? WHERE id=?', (title, description, id))
        conn.commit()
        conn.close()
        flash('Course updated successfully!', 'success')
        return redirect(url_for('courses.list_courses'))

    course = conn.execute('SELECT * FROM courses WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('courses/edit.html', course=course)

@course_bp.route('/courses/delete/<int:id>', methods=['POST'])
def delete_course(id):
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    conn = get_connection()
    conn.execute('DELETE FROM courses WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Course deleted successfully!', 'success')
    return redirect(url_for('courses.list_courses'))

@course_bp.route('/courses/<int:id>')
def course_detail(id):
    conn = get_connection()
    course = conn.execute('''
        SELECT courses.*, users.name as teacher_name
        FROM courses LEFT JOIN users ON courses.teacher_id = users.id
        WHERE courses.id = ?
    ''', (id,)).fetchone()

    materials = conn.execute('SELECT * FROM materials WHERE course_id = ?', (id,)).fetchall()
    enrollments = conn.execute('''
        SELECT users.name as student_name, users.email as student_email
        FROM enrollments JOIN users ON enrollments.student_id = users.id
        WHERE enrollments.course_id = ?
    ''', (id,)).fetchall()
    conn.close()

    if not course:
        flash('Course not found.', 'error')
        return redirect(url_for('courses.list_courses'))

    return render_template('courses/detail.html', course=course, materials=materials, enrollments=enrollments)

@course_bp.route('/courses/action/<action_type>/<item_name>')
def mock_action(action_type, item_name):
    return render_template('courses/action_success.html', action_type=action_type, item_name=item_name)



