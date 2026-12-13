from flask import Blueprint, render_template, request, redirect, url_for, session
from backend.database import get_connection
from werkzeug.security import check_password_hash, generate_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        
        conn = get_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ? AND role = ?", (email, role)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['name'] = user['name']
            
            if role == 'student':
                return redirect(url_for('student.dashboard'))
            elif role == 'teacher':
                return redirect(url_for('teacher.dashboard'))
        else:
            return "Invalid Credentials! <a href='/'>Try again</a>"
            
    return render_template('auth/login.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role') # <-- YEH LINE ZAROORI HAI (HTML se role uthayega)
        
        conn = get_connection()
        try:
            # Yahan hum role bhi database mein save kar rahe hain
            conn.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                         (name, email, generate_password_hash(password), role))
            conn.commit()
            conn.close()
            return redirect(url_for('auth.login'))
        except:
            conn.close()
            return "Email already exists! <a href='/signup'>Try again</a>"
            
    return render_template('auth/signup.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))


