from fastapi import FastAPI, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from . import database, models, schemas, crud
from contextlib import asynccontextmanager

# Lifecycle to create tables on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with database.engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
    yield

app = FastAPI(
    title="Student Course Enrollment Service",
    lifespan=lifespan
)

# --- Students ---

@app.post("/create-student", response_model=schemas.StudentResponse, status_code=status.HTTP_201_CREATED)
async def create_student(student: schemas.StudentCreate, db: AsyncSession = Depends(database.get_db)):
    """Create student"""
    return await crud.create_student(db, student)

@app.get("/get-students", response_model=List[schemas.StudentResponse])
async def list_students(
    offset: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(database.get_db)
):
    """List students with pagination"""
    return await crud.get_students(db, skip=offset, limit=limit)

@app.get("/get-student-by-id/{id}", response_model=schemas.StudentResponse)
async def get_student_by_id(id: int, db: AsyncSession = Depends(database.get_db)):
    """Get student by id"""
    return await crud.get_student_by_id(db, id)

# --- Courses ---

@app.post("/create-course", response_model=schemas.CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(course: schemas.CourseCreate, db: AsyncSession = Depends(database.get_db)):
    """Create course"""
    return await crud.create_course(db, course)

@app.get("/get-courses", response_model=List[schemas.CourseResponse])
async def list_courses(
    offset: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(database.get_db)
):
    """List courses with pagination"""
    return await crud.get_courses(db, skip=offset, limit=limit)

@app.get("/get-course-by-id/{id}", response_model=schemas.CourseResponse)
async def get_course_by_id(id: int, db: AsyncSession = Depends(database.get_db)):
    """Get course by id"""
    return await crud.get_course_by_id(db, id)

# --- Enrollments ---

@app.post("/enrollment-student", response_model=schemas.EnrollmentResponse, status_code=status.HTTP_201_CREATED)
async def enroll_student(enrollment: schemas.EnrollmentCreate, db: AsyncSession = Depends(database.get_db)):
    """Enroll a student to a course"""
    return await crud.enroll_student(db, enrollment)

@app.get("/get-enrollments", response_model=List[schemas.EnrollmentResponse])
async def list_enrollments(
    student_id: Optional[int] = Query(None),
    course_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: AsyncSession = Depends(database.get_db)
):
    """List enrollments with optional filters"""
    return await crud.get_enrollments(db, student_id, course_id, status_filter)

@app.patch("/cancel-enrollment/{enrolment_id}", response_model=schemas.EnrollmentResponse)
async def cancel_enrollment(enrolment_id: int, db: AsyncSession = Depends(database.get_db)):
    """Cancel enrollment (set status to cancelled)"""
    return await crud.cancel_enrollment(db, enrolment_id)
