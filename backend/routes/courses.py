from flask import Blueprint, render_template, request, redirect, url_for, session
from backend.database import get_connection

# YEH LINE ZAROORI HAI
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
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        teacher_id = session.get('user_id')
        
        conn = get_connection()
        conn.execute('INSERT INTO courses (title, description, teacher_id) VALUES (?, ?, ?)', 
                     (title, description, teacher_id))
        conn.commit()
        conn.close()
        return redirect(url_for('courses.list_courses'))
    return render_template('courses/create.html')

@course_bp.route('/courses/<int:id>')
def course_detail(id):
    conn = get_connection()
    course = conn.execute('SELECT * FROM courses WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('courses/detail.html', course=course)

@course_bp.route('/courses/action/<action_type>/<item_name>')
def mock_action(action_type, item_name):
    return render_template('courses/action_success.html', action_type=action_type, item_name=item_name)


