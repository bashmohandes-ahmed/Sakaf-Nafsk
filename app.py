import os
import re
import secrets

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime, timezone

# --- App and Database Configuration ---
# Templates live next to app.py in this repo (no templates/ folder).
app = Flask(__name__, template_folder='.')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///site.db')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('SESSION_COOKIE_SECURE') == '1'
db = SQLAlchemy(app)

# --- Database Models ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    questions = db.relationship('Question', backref='author', lazy=True)
    answers = db.relationship('Answer', backref='author', lazy=True)

    def __repr__(self):
        return f"<User {self.username}>"

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    answers = db.relationship('Answer', backref='question', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Question {self.title}>"

class Answer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)

    def __repr__(self):
        return f"<Answer {self.content[:30]}...>"

# --- Create Database Tables ---
with app.app_context():
    db.create_all()

EMAIL_RE = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]{2,}$')


def validate_signup(username, email, password):
    if not (3 <= len(username) <= 80):
        return 'Username must be between 3 and 80 characters.'
    if not EMAIL_RE.match(email):
        return 'Please enter a valid email address.'
    if len(password) < 8:
        return 'Password must be at least 8 characters.'
    return None


# --- Routes ---

@app.route('/')
def home():
    if 'user_id' not in session:
        flash('Please log in or create a new account.', 'info')
        return redirect(url_for('login'))

    questions = Question.query.order_by(Question.date_posted.desc()).all()
    return render_template('index.html', questions=questions)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if 'user_id' in session:
        return redirect(url_for('home'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        error = validate_signup(username, email, password)
        if error:
            flash(error, 'danger')
            return render_template('signup.html')

        existing_user = User.query.filter_by(username=username).first()
        existing_email = User.query.filter_by(email=email).first()

        if existing_user:
            flash('This username is already taken. Please choose another.', 'danger')
        elif existing_email:
            flash('This email is already registered. Please use another email.', 'danger')
        else:
            new_user = User(username=username, email=email,
                            password_hash=generate_password_hash(password))
            db.session.add(new_user)
            db.session.commit()
            flash('Your account has been created successfully! You can now log in.', 'success')
            return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('home'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid email or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/ask', methods=['GET', 'POST'])
def ask_question():
    if 'user_id' not in session:
        flash('Please log in to ask a question.', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form.get('question_title', '').strip()
        content = request.form.get('question_content', '').strip()
        if not title or len(title) > 200 or not content:
            flash('A question needs a title (max 200 characters) and a body.', 'danger')
            return render_template('ask.html')
        user_id = session['user_id']

        new_question = Question(title=title, content=content, user_id=user_id)
        db.session.add(new_question)
        db.session.commit()
        flash('Your question has been posted successfully!', 'success')
        return redirect(url_for('home'))
    return render_template('ask.html')

@app.route('/question/<int:question_id>')
def question_detail(question_id):
    question = db.get_or_404(Question, question_id)
    answers = (Answer.query.filter_by(question_id=question_id)
               .options(db.joinedload(Answer.author))
               .order_by(Answer.date_posted.asc()).all())

    question_author = db.session.get(User, question.user_id)
    answers_with_authors = [
        {'answer': answer, 'author_username': answer.author.username}
        for answer in answers
    ]

    return render_template('question_detail.html',
                           question=question,
                           question_author=question_author,
                           answers_with_authors=answers_with_authors)

@app.route('/question/<int:question_id>/answer', methods=['POST'])
def add_answer(question_id):
    if 'user_id' not in session:
        flash('Please log in to add an answer.', 'warning')
        return redirect(url_for('login'))

    question = db.get_or_404(Question, question_id)
    content = request.form.get('answer_content', '').strip()
    if not content:
        flash('An answer cannot be empty.', 'warning')
        return redirect(url_for('question_detail', question_id=question.id))
    user_id = session['user_id']

    new_answer = Answer(content=content, user_id=user_id, question_id=question.id)
    db.session.add(new_answer)
    db.session.commit()
    flash('Your answer has been added successfully!', 'success')
    return redirect(url_for('question_detail', question_id=question.id))

# --- Run the Application ---
if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')