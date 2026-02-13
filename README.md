# Student Course Enrollment Service

A RESTful API built with **FastAPI** and **PostgreSQL** for managing students, courses, and enrollments.

## Features
- **Student Management**: Create and list students.
- **Course Management**: Create and list courses with capacity.
- **Enrollment Management**: Enroll students, enforce capacity limits, and cancel enrollments.
- **Validation**:
  - Pydantic models for data validation.
  - Unique email for students.
  - Unique code for courses.
  - Capacity checks for courses.
  - Duplicate enrollment prevention.

## Implemented Endpoints
All endpoints specified in the assignment document have been implemented:

### Student Endpoints
- `POST /create-student`: Create a new student.
- `GET /get-students`: List all students (with pagination).
- `GET /get-student-by-id/{id}`: Retrieve a student by ID.

### Course Endpoints
- `POST /create-course`: Create a new course.
- `GET /get-courses`: List all courses (with pagination).
- `GET /get-course-by-id/{id}`: Retrieve a course by ID.

### Enrollment Endpoints
- `POST /enrollment-student`: Enroll a student in a course.
- `GET /get-enrollments`: List all enrollments (supports filtering by student_id, course_id, or status).
- `PATCH /cancel-enrollment/{enrolment_id}`: Cancel an existing enrollment.

## Setup Requirements
1. Python 3.10+
2. PostgreSQL Database

## Installation

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate     # Windows
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure Database:
   Ensure you have a PostgreSQL database running. You can set one up locally or use Docker:
   ```bash
   # Example: Run PostgreSQL in Docker
   docker run --name school-db-postgres -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=school_db -p 5432:5432 -d postgres
   ```

   Create a `.env` file in the root directory and add your connection string:
   ```env
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/school_db
   ```

4. Run the API:
   ```bash
   uvicorn app.main:app --reload
   ```

## Example Commands (cURL)

### Create Student
```bash
curl -X POST "http://127.0.0.1:8000/create-student" \
     -H "Content-Type: application/json" \
     -d '{"full_name": "John Doe", "email": "john@example.com"}'
```

### Create Course
```bash
curl -X POST "http://127.0.0.1:8000/create-course" \
     -H "Content-Type: application/json" \
     -d '{"title": "Intro to CS", "code": "CS101", "capacity": 2}'
```

### Enroll Student (Success)
```bash
curl -X POST "http://127.0.0.1:8000/enrollment-student" \
     -H "Content-Type: application/json" \
     -d '{"student_id": 1, "course_id": 1}'
```

### List Enrollments (with filters)
```bash
curl -X GET "http://127.0.0.1:8000/get-enrollments?student_id=1&status=active"
```

### Cancel Enrollment
```bash
curl -X PATCH "http://127.0.0.1:8000/cancel-enrollment/1"
```