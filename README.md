# 🎓 Learning Management System (LMS)

A comprehensive, web-based Learning Management System built with Python and Flask. This platform streamlines academic activities by providing dedicated dashboards for Students and Teachers, enabling course management, material distribution, assignment submissions, and result tracking.

![GitHub Actions Workflow Status](https://img.shields.io/badge/CI%2FCD-Passing-brightgreen)
![Python Version](https://img.shields.io/badge/Python-3.11-blue)
![Framework](https://img.shields.io/badge/Framework-Flask-lightgrey)

---

## 📖 Table of Contents
- [Features](#-features)
- [Technology Stack](#-technology-stack)
- [Project Architecture](#-project-architecture)
- [Installation & Setup](#-installation--setup)
- [Running the Application](#-running-the-application)
- [Testing & CI/CD](#-testing--cicd)
- [Team Members](#-team-members)

---

## ✨ Features

### 🔐 Authentication & Role-Based Access Control (RBAC)
- Secure Login and Signup system using hashed passwords.
- Strict role separation: Students and Teachers are redirected to their respective dashboards.

### 🧑‍🏫 Teacher Module
- **Course Management:** Create, Read, Update, and Delete (CRUD) courses.
- **Material Upload:** Upload study materials (PDFs/PPTs) securely to the server.
- **Assignment Management:** Create assignments with deadlines and total marks.
- **Grading & Feedback:** Evaluate student submissions and provide personalized feedback.

### 🧑‍🎓 Student Module
- **Course Enrollment:** Browse available courses and enroll.
- **Study Materials:** Download course materials uploaded by teachers.
- **Assignments:** View pending assignments, download instructions, and submit completed files.
- **Results & Feedback:** View obtained marks, percentages, and teacher feedback.

---

## 🛠 Technology Stack
- **Backend:** Python 3.11, Flask
- **Database:** SQLite (Relational, File-based)
- **Frontend:** HTML5, CSS3, JavaScript, Font Awesome
- **Testing:** Pytest
- **CI/CD:** GitHub Actions
- **Version Control:** Git & GitHub

---

## 📂 Project Architecture
```text
Learning-Management-System/
├── backend/
│   ├── database.py        # SQLite Connection & Schema
│   └── routes/            # Flask Blueprints
│       ├── auth.py        # Login/Signup
│       ├── courses.py     # Course Management
│       ├── student.py     # Student Routes
│       ├── teacher.py     # Teacher Routes
│       └── results.py     # Results & Feedback
├── templates/             # HTML UI (Jinja2)
├── static/                # CSS, JS, and Uploads (Files/Submissions)
├── tests/                 # Pytest Automation (5 Modules)
├── .github/workflows/     # CI/CD Pipeline (ci.yml)
├── run.py                 # Flask App Entry Point
├── requirements.txt
└── README.md

🚀 Installation & Setup

1. Clone the repository:
git clone https://github.com/maryamghaffar1234m-png/Learning-Management-System.git
cd Learning-Management-System

2. Create a virtual environment:
python -m venv venv
# Activate on Windows:
venv\Scripts\activate
# Activate on Mac/Linux:
source venv/bin/activate

3. Install dependencies:
pip install -r requirements.txt

4. Initialize the Database:
The database (lms.db) initializes automatically when you run the app for the first time.

💻 Running the Application
Start the Flask development server:
python run.py
Open your browser and navigate to: http://127.0.0.1:5000

Default Test Accounts:

Teacher: teacher@lms.com | Password: 123

Student: student@lms.com | Password: 123

🧪 Testing & CI/CD
We follow strict automated testing practices. The tests/ directory contains individual test suites for every module:
python -m pytest tests/

Continuous Integration (CI):
Every push to the development or main branch triggers a GitHub Actions pipeline. The pipeline installs dependencies, runs flake8 for code quality, and executes all Pytest files. Merges are only allowed if the pipeline displays a Green Tick (✔️).

👥 Team Members
This project was developed as a collaborative effort for the Software Construction & Development (SCD) course:

Maryam Ghaffar (035)

Maham Zahra (033)

Shumaila (054)

Musfirah Maqsood (041)

