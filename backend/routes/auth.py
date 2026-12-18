from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from backend.database import get_connection
from werkzeug.security import check_password_hash, generate_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', '').strip()

        if not email or not password or not role:
            flash("Please fill in all fields.", "error")
            return render_template('auth/login.html')

        conn = get_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ? AND role = ?", (email, role)).fetchone()
        conn.close()

        if not user:
            flash("No account found with this email and selected role.", "error")
            return render_template('auth/login.html')
        elif not check_password_hash(user['password'], password):
            flash("Incorrect password. Please try again.", "error")
            return render_template('auth/login.html')
        else:
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['name'] = user['name']
            if role == 'student':
                return redirect(url_for('student.dashboard'))
            elif role == 'teacher':
                return redirect(url_for('teacher.dashboard'))

    return render_template('auth/login.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'student')

        if not name or not email or not password:
            flash("Please fill in all required fields.", "error")
            return render_template('auth/signup.html')

        conn = get_connection()
        existing = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            conn.close()
            flash("Email already registered. Please login instead.", "error")
            return render_template('auth/signup.html')

        conn.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                     (name, email, generate_password_hash(password), role))
        conn.commit()
        conn.close()
        flash("Account created successfully! Please login.", "success")
        return redirect(url_for('auth.login'))

    return render_template('auth/signup.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))
