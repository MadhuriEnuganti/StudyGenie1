from flask import Flask, render_template, request, redirect
from models import db, User
from flask_login import LoginManager, login_user, logout_user, login_required
import math

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

# Initialize database
db.init_app(app)

# Initialize login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/')
def home():
    return redirect('/login')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            password=request.form['password'],
            syllabus=request.form['syllabus'],
            study_hours=request.form['hours']
        )
        db.session.add(user)
        db.session.commit()
        return redirect('/login')
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect('/dashboard')
        else:
            return "Invalid username or password"
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/login')


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')


@app.route('/generate_plan', methods=['POST'])
@login_required
def generate_plan():
    syllabus = request.form['syllabus']
    hours = float(request.form['hours'])

    # Split topics by comma
    topics = [topic.strip() for topic in syllabus.split(",") if topic.strip() != ""]

    if not topics:
        return "Please enter syllabus topics separated by commas."

    total_topics = len(topics)

    # Calculate time per topic
    time_per_topic = round(hours / total_topics, 2)

    # Generate structured plan
    plan = "<h2>Your Personalized Study Plan</h2>"
    plan += "<ul>"

    for i, topic in enumerate(topics, start=1):
        plan += f"<li><b>Session {i}:</b> Study <b>{topic}</b> for {time_per_topic} hours</li>"

    plan += "</ul>"

    plan += "<br><h3>Tips:</h3>"
    plan += "<ul>"
    plan += "<li>Take 5-10 minute break after every session.</li>"
    plan += "<li>Revise difficult topics before sleeping.</li>"
    plan += "<li>Practice 5 questions after each topic.</li>"
    plan += "</ul>"

    return plan


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
