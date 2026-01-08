# Main Login & Backend For Volunteerly


# Prerequisites for app
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from sqlalchemy import or_


# Defining the application using Flask backend
app = Flask(__name__)
# Secret key for authentication and sessions
app.config['SECRET_KEY'] = 'your-secret-key-here'
# Database defining using SQLAlchemy 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///volunteerly_new.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
# Using Flask Login manager for login and session handling
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login' 

# Create foreign keys and connections between user table and task table.
task_volunteers = db.Table('task_volunteers',
    db.Column('task_id', db.Integer, db.ForeignKey('task.id'), primary_key=True),
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True)
)

# Database model with predefined tables for USERS
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(128))
    tasks_created = db.relationship('Task', backref='creator', lazy=True)
    tasks_volunteered = db.relationship('Task', secondary='task_volunteers', backref=db.backref('volunteers', lazy='dynamic'))
    ratings_received = db.relationship('Rating', backref='volunteer', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('task_id', 'volunteer_id', name='unique_task_volunteer_rating'),
    )

# Database model with predefined tables for TASKS
class Task(db.Model):
    __tablename__ = 'task'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='pending')
    progress = db.Column(db.Integer, default=0)
    is_archived = db.Column(db.Boolean, default=False)
    creator_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    ratings = db.relationship('Rating', backref='task', lazy=True)

    def __init__(self, title, description, location, due_date, user_id):
        self.title = title
        self.description = description
        self.location = location
        self.due_date = due_date
        self.creator_id = user_id
        self.status = 'pending'
        self.progress = 0
        self.is_archived = False

# Session manager loading the user data for the right session.
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create database tables
with app.app_context():
    db.create_all()  # Only create tables if they don't exist
    
    # Create a test user and task if none exist
    if not User.query.first():
        test_user = User(email='test@example.com', name='Sample User')
        test_user.set_password('Test123!@#')
        db.session.add(test_user)
        db.session.commit()
        
        # Create a test task
        test_task = Task(
            title='Sample Task',
            description='This is a sample task to test the display functionality.',
            location='Test Location',
            due_date=datetime.utcnow(),
            user_id=test_user.id
        )
        db.session.add(test_task)
        db.session.commit()

# Index page route.
@app.route('/')
def index(): #logic for index page
    try:
        search_query = request.args.get('search', '').strip() #search bar logic
        sort_order = request.args.get('sort', 'newest') #sort functionality logic
        
        # Base query for non-archived tasks
        query = Task.query.filter_by(is_archived=False) #showing only active tasks and not archived tasks in the index page.
        
        #if the user searches to filter the tasks from their query.
        if search_query:
            search_term = f"%{search_query}%"
            query = query.filter(
                or_(
                    Task.title.ilike(search_term), #comparing search query to tasks title, description and location to find the correct tasks.
                    Task.description.ilike(search_term),
                    Task.location.ilike(search_term)
                )
            )
        
        # sort from created at date ascending and descending when the user selects either.
        if sort_order == 'oldest':
            query = query.order_by(Task.created_at.asc())
        else:  
            query = query.order_by(Task.created_at.desc())
        
        tasks = query.all() #if no query in search then show all tasks
    except Exception as e:
        flash('An error occurred while loading tasks. Please try again.', 'error')
        tasks = []
    return render_template('index.html', tasks=tasks, is_home=True) #render home page when at /index

#route for register page 
@app.route('/register', methods=['GET', 'POST'])
def register(): #logic for register page
    if request.method == 'POST':
        email = request.form.get('email') #get info from register form
        name = request.form.get('name')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match!')
            return redirect(url_for('register'))
        
        #checking if password meets prerequisites as outlined in the register page.
        if len(password) < 8:
            flash('Password must be at least 8 characters long')
            return redirect(url_for('register'))
        
        if not any(char.isupper() for char in password):
            flash('Password must contain at least one uppercase letter')
            return redirect(url_for('register'))
            
        if not any(char.islower() for char in password):
            flash('Password must contain at least one lowercase letter')
            return redirect(url_for('register'))
            
        if not any(char.isdigit() for char in password):
            flash('Password must contain at least one number')
            return redirect(url_for('register'))
            
        if not any(char in '@$!%*?&' for char in password):
            flash('Password must contain at least one special character (@$!%*?&)')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return redirect(url_for('register'))
        
        user = User(email=email, name=name)
        user.set_password(password)
        db.session.add(user) #adding user data to DB
        db.session.commit()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    return render_template('register.html')

#login route
@app.route('/login', methods=['GET', 'POST'])
def login(): #login page logic
    if request.method == 'POST':
        email = request.form.get('email') #get info for login details
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first() #find the user email in DB
        
        if user and user.check_password(password): #checking if user password matches DB password.
            login_user(user)
            return redirect(url_for('index'))
        
        flash('Invalid email or password')
    return render_template('login.html') #if login not successful

#logout route
@app.route('/logout')
@login_required #must be logged in
def logout():
    logout_user() #use the logout function to end session and redirect to index page.
    return redirect(url_for('index'))

#create task route
@app.route('/create_task', methods=['GET', 'POST'])
@login_required #must be loggedin
def create_task():
    if request.method == 'POST': #getting details for new task from form in create task page.
        title = request.form.get('title')
        description = request.form.get('description')
        location = request.form.get('location')
        due_date_str = request.form.get('due_date')
        
        #changing string to datetime format to store in DB
        try:
            due_date = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M')
        except (ValueError, TypeError):
            flash('Invalid date format', 'error')
            return redirect(url_for('create_task'))
        
        task = Task(
            title=title,
            description=description,
            location=location,
            due_date=due_date,
            user_id=current_user.id
        ) #predifing the task table for each task
        
        db.session.add(task) #adding task to table DB
        db.session.commit()
        flash('Task created successfully!', 'success')
        return redirect(url_for('index')) 
    
    return render_template('create_task.html')

#view task route
@app.route('/task/<int:task_id>')
@login_required #must be loggedin
def view_task(task_id):
    task = Task.query.get_or_404(task_id) #get task details from DB
    if task.is_archived:
        return redirect(url_for('archived_tasks')) #if the task is archived then redirect to archived tasks
    return render_template('view_task.html', task=task, is_home=False)

#volunteer route
@app.route('/volunteer/<int:task_id>', methods=['POST'])
@login_required #must be loggedin
def volunteer(task_id):
    task = Task.query.get_or_404(task_id)
    if current_user not in task.volunteers: #if the user isnt a volunteer then add to volunteer list for specific task.
        task.volunteers.append(current_user)
        db.session.commit()
    return redirect(url_for('view_task', task_id=task_id))

#update progress bar
@app.route('/update_progress/<int:task_id>', methods=['POST'])
@login_required #must be loggedin
def update_progress(task_id):
    task = Task.query.get_or_404(task_id)
    if current_user not in task.volunteers and current_user != task.creator: #if the user is not allowed to update progress
        flash('You are not authorized to update this task.')
        return redirect(url_for('view_task', task_id=task_id))
    
    progress = int(request.form.get('progress', 0))
    task.progress = progress
    
    # Archive task if progress is 100%
    if progress == 100:
        task.is_archived = True
        flash('Task completed and archived!')
        db.session.commit()
        return redirect(url_for('archived_tasks'))
    else:
        flash('Progress updated successfully!') #if progress is not 100%
        db.session.commit()
        return redirect(url_for('view_task', task_id=task_id))

#archived task route
@app.route('/archived')
@login_required #must be loggedin
def archived_tasks():
    tasks = Task.query.filter_by(is_archived=True).all() #show tasks that are archived 
    return render_template('archived.html', tasks=tasks)

#about page route
@app.route('/about')
def about():
    return render_template('about.html') #show about page.
#unarchive task route
@app.route('/unarchive/<int:task_id>', methods=['POST'])
@login_required #must be loggedin
def unarchive_task(task_id):
    task = Task.query.get_or_404(task_id)
    if current_user == task.creator: #only do it if the task owner unarchives
        task.is_archived = False 
        task.progress = 0 #set task progress to 0%
        db.session.commit()
        flash('Task unarchived and reset to 0% progress')
    return redirect(url_for('archived_tasks')) 

# Rate volunteer route
@app.route('/rate_volunteer/<int:task_id>/<int:volunteer_id>', methods=['POST'])
@login_required
def rate_volunteer(task_id, volunteer_id):
    task = Task.query.get_or_404(task_id)
    if current_user != task.creator:
        flash('Only the task creator can rate volunteers')
        return redirect(url_for('view_task', task_id=task_id))
    
    rating_value = int(request.form.get('rating', 0))
    if not 1 <= rating_value <= 5:
        flash('Invalid rating value')
        return redirect(url_for('view_task', task_id=task_id))
    
    # Check if volunteer is actually part of the task
    if volunteer_id not in [v.id for v in task.volunteers]:
        flash('Invalid volunteer')
        return redirect(url_for('view_task', task_id=task_id))
    
    # Update or create rating
    rating = Rating.query.filter_by(task_id=task_id, volunteer_id=volunteer_id).first()
    if rating:
        rating.rating = rating_value
    else:
        rating = Rating(task_id=task_id, volunteer_id=volunteer_id, rating=rating_value)
        db.session.add(rating)
    
    db.session.commit()
    flash('Rating submitted successfully!')
    return redirect(url_for('view_task', task_id=task_id))

#run app
if __name__ == '__main__':
    app.run(debug=True) 