# Student Record Management System

This project is a Flask and ReactPy based student management app backed by SQLite.

## Features

- Administrator login and logout
- Add, view, search, update, and delete student records
- REST APIs that return JSON
- Responsive HTML and CSS UI
- SQLite database created automatically on first run

## Default Login

- Username: `admin`
- Password: `admin123`

## Install

```bash
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Then open the app in your browser at the address printed in the terminal.

## API Endpoints

- `POST /api/login`
- `POST /api/logout`
- `GET /api/students`
- `GET /api/student/`
- `POST /api/student`
- `PUT /api/student/`
- `DELETE /api/student/`
