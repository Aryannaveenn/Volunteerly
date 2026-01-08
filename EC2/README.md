# Volunteerly Application

This is a Flask-based web application for managing volunteer activities. This guide will help you set up and run the application on your local machine.

## Prerequisites

1. Before you begin, make sure you have the following installed on your computer:
      - Python 3.8 or higher
      - pip (Python package installer)

2. Ensure the file structure is correct:
   
   Volunteerly/
   ├── app.py
   ├── requirements.txt
   ├── volunteerly_new.db
   ├── static/
   │   ├── css/
   │   └── js/
   ├── templates/
   │   ├── about.html
   │   ├── archived.html
   │   ├── base.html
   │   ├── create_task.html
   │   ├── index.html
   │   ├── login.html
   │   ├── register.html
   │   ├── task.html
   │   └── view_task.html
   └── instance/
   

## Step-by-Step Volunteerly Setup Guide

### 1. Get the Code

Download the code from the OneDrive folder named "AryanEC2", download the folder named "Volunteerly" which contains the codebase for the application.

Then move the "Volunteerly" folder to your desktop.

### 2. Install Dependencies
1. Open your terminal/command prompt using windows+r, then typing "cmd"

2. Navigate to the project directory using: 

  1. "cd Desktop"
  2.  "cd Volunteerly"
   
3. Install all required packages using:
   
   "pip install -r requirements.txt"
   

This will install the following packages:
- Flask 2.3.3
- Flask-SQLAlchemy 3.1.1
- Flask-Login 0.6.2
- Flask-WTF 1.2.1
- email-validator 2.1.0
- Werkzeug 2.3.7

### 3. Run the Application
1. Make sure you're in the project directory of Volunteerly (/Desktop/Volunteerly)
2. Start the application using:
   
   python app.py
   
3. Open your web browser and go to:
   
   http://localhost:5000
   

