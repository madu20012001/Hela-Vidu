from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
import json

app = Flask(__name__)
app.secret_key = "helavidu_secret_key_2026"

# 1. Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///helavidu.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 2. Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    contact_info = db.Column(db.String(100), unique=True, nullable=False)
    grade = db.Column(db.String(50))
    questions_attempted = db.Column(db.Integer, default=0)
    is_subscribed = db.Column(db.Boolean, default=False)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    grade = db.Column(db.String(50))      
    stream = db.Column(db.String(50))     
    subject = db.Column(db.String(100))   
    lesson = db.Column(db.String(100))    
    question_text = db.Column(db.Text, nullable=False)
    option_1 = db.Column(db.String(200))
    option_2 = db.Column(db.String(200))
    option_3 = db.Column(db.String(200))
    option_4 = db.Column(db.String(200))
    correct_option = db.Column(db.Integer)

with app.app_context():
    db.create_all()

ADMIN_PASSWORD = "maduka123"

# --- USER ROUTES ---

@app.route('/')
def home():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    contact = request.form.get('contact')
    user = User.query.filter_by(contact_info=contact).first()
    if not user:
        user = User(contact_info=contact)
        db.session.add(user)
        db.session.commit()
    session['user_id'] = user.id
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('home'))
    return render_template('dashboard.html')

@app.route('/subjects')
def subjects():
    grade = request.args.get('grade')
    return render_template('subjects.html', grade=grade)

@app.route('/lessons')
def lessons():
    grade = request.args.get('grade')
    subject = request.args.get('subject')
    lessons_query = db.session.query(Question.lesson).filter_by(grade=grade, subject=subject).distinct().all()
    lessons_list = [l[0] for l in lessons_query]
    return render_template('lessons.html', grade=grade, subject=subject, lessons=lessons_list)

@app.route('/quiz')
def quiz():
    if 'user_id' not in session: return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    
    if user.questions_attempted >= 30 and not user.is_subscribed:
        return render_template('payment.html')
        
    grade = request.args.get('grade')
    subject = request.args.get('subject')
    lesson = request.args.get('lesson')
    
    questions = Question.query.filter_by(grade=grade, subject=subject, lesson=lesson).all()
    quiz_data = [{"id": q.id, "question": q.question_text, "options": [q.option_1, q.option_2, q.option_3, q.option_4], "answer": q.correct_option} for q in questions]
    
    return render_template('quiz.html', quiz_json=json.dumps(quiz_data), lesson=lesson)

@app.route('/update_score', methods=['POST'])
def update_score():
    if 'user_id' not in session: return jsonify({"error": "Unauthorized"}), 401
    user = User.query.get(session['user_id'])
    if not user.is_subscribed:
        user.questions_attempted += 1
        db.session.commit()
    return jsonify({"count": user.questions_attempted, "subscribed": user.is_subscribed})

# --- ADMIN ROUTES ---

@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_panel'))
        else:
            return "මුරපදය වැරදියි! <a href='/admin'>නැවත උත්සාහ කරන්න</a>"

    if not session.get('admin_logged_in'):
        return render_template('admin.html', authenticated=False)

    all_questions = Question.query.order_by(Question.id.desc()).all()
    all_users = User.query.all()
    return render_template('admin.html', questions=all_questions, users=all_users, authenticated=True)

@app.route('/admin/add', methods=['POST'])
def admin_add_question():
    if not session.get('admin_logged_in'): return redirect(url_for('admin_panel'))
    
    new_q = Question(
        grade=request.form.get('grade'),
        stream=request.form.get('stream', 'None'),
        subject=request.form.get('subject'),
        lesson=request.form.get('lesson'),
        question_text=request.form.get('question'),
        option_1=request.form.get('opt1'),
        option_2=request.form.get('opt2'),
        option_3=request.form.get('opt3'),
        option_4=request.form.get('opt4'),
        correct_option=int(request.form.get('answer'))
    )
    db.session.add(new_q)
    db.session.commit()
    return redirect(url_for('admin_panel'))

@app.route('/admin/delete_question/<int:q_id>')
def delete_question(q_id):
    if not session.get('admin_logged_in'): return redirect(url_for('admin_panel'))
    q = Question.query.get(q_id)
    if q:
        db.session.delete(q)
        db.session.commit()
    return redirect(url_for('admin_panel'))

@app.route('/admin/approve/<int:user_id>')
def approve_user(user_id):
    if not session.get('admin_logged_in'): return redirect(url_for('admin_panel'))
    user = User.query.get(user_id)
    if user:
        user.is_subscribed = True
        db.session.commit()
    return redirect(url_for('admin_panel'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_panel'))

if __name__ == '__main__':
    app.run(debug=False)