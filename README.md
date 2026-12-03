# Student Task Manager – Multi-Student Edition

A responsive, full-stack Student Task Management System built using Python Flask and SQLite. The application allows multiple students to register, log in and manage their personal academic tasks through individual dashboards.

## Features

- Student registration with name, email and password
- Secure login and logout functionality
- Password hashing using Werkzeug
- Individual dashboards for each student
- Add, view, edit and delete tasks
- Mark tasks as completed or pending
- Dashboard statistics for total, pending and completed tasks
- SQLite database for persistent data storage
- User-specific task access and ownership protection
- Responsive and modern user interface

## Technologies Used

- **Frontend:** HTML5, CSS3
- **Backend:** Python, Flask
- **Database:** SQLite
- **Authentication:** Flask Sessions and Werkzeug Password Hashing
- **Development Environment:** Visual Studio Code

## Project Structure

```text
Student_Task_Manager/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── index.html
│   └── edit.html
│
└── static/
    └── css/
        └── style.css
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/dacharlarohithchowdary-droid/student_task_manger.git
```

### 2. Open the project folder

```bash
cd student_task_manger
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment (Windows PowerShell)

```powershell
.\venv\Scripts\Activate
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

Visit:

http://127.0.0.1:5000

Register a student account and start managing your tasks.

## Database

The application uses SQLite to store:

- Student account details
- Hashed passwords
- Student tasks
- Task completion status
- Task ownership information

## Security

- Passwords are stored as secure hashes.
- Login is required to access task management features.
- Students can access only their own tasks.
- Task edit, completion and deletion operations check task ownership.

**Deployment note:** This project is intended for educational and local use. Before public deployment, configure a strong secret key, disable debug mode, enable HTTPS, add CSRF protection and review production security settings.

## Author

Developed as a Student Task Management project using Python Flask and SQLite.

## License

This project is developed for educational purposes.