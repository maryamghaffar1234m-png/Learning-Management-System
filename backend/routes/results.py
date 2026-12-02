from flask import Blueprint, render_template, session, redirect, url_for
from backend.database import get_connection

results_bp = Blueprint('results', __name__)

@results_bp.route('/results')
def view_results():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    student_id = session['user_id']
    conn = get_connection()
    
    # Asli Database se marks fetch karein
    results_data = conn.execute('SELECT * FROM results WHERE student_id = ?', (student_id,)).fetchall()
    conn.close()
    
    # Marks aur Percentage calculate karein
    total_obtained = sum(item['marks_obtained'] for item in results_data)
    total_max = sum(item['total_marks'] for item in results_data)
    percentage = round((total_obtained / total_max) * 100, 1) if total_max > 0 else 0
    
    student_info = {"name": session['name'], "roll_no": "041", "semester": "5th"}

    return render_template('results/view_results.html', 
                           student=student_info, 
                           results=results_data, 
                           total_obtained=total_obtained,
                           total_max=total_max,
                           percentage=percentage)

@results_bp.route('/results/feedback')
def feedback_page():
    return redirect(url_for('results.view_results'))
