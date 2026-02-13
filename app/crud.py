from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from typing import Optional
from . import models, schemas

# --- Student CRUD ---
async def create_student(db: AsyncSession, student: schemas.StudentCreate):
    # Check email uniqueness
    stmt = select(models.Student).where(models.Student.email == student.email)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Student with this email already exists"
        )
    
    db_student = models.Student(
        full_name=student.full_name,
        email=student.email
    )
    db.add(db_student)
    await db.commit()
    await db.refresh(db_student)
    return db_student

async def get_students(db: AsyncSession, skip: int = 0, limit: int = 100):
    stmt = select(models.Student).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_student_by_id(db: AsyncSession, student_id: int):
    stmt = select(models.Student).where(models.Student.id == student_id)
    result = await db.execute(stmt)
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

# --- Course CRUD ---
async def create_course(db: AsyncSession, course: schemas.CourseCreate):
    # Check code uniqueness
    stmt = select(models.Course).where(models.Course.code == course.code)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Course with this code already exists"
        )

    db_course = models.Course(
        title=course.title,
        code=course.code,
        capacity=course.capacity
    )
    db.add(db_course)
    await db.commit()
    await db.refresh(db_course)
    return db_course

async def get_courses(db: AsyncSession, skip: int = 0, limit: int = 100):
    stmt = select(models.Course).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_course_by_id(db: AsyncSession, course_id: int):
    stmt = select(models.Course).where(models.Course.id == course_id)
    result = await db.execute(stmt)
    course = result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

# --- Enrollment CRUD ---
async def enroll_student(db: AsyncSession, enrollment: schemas.EnrollmentCreate):
    # Check if student exists
    student = await get_student_by_id(db, enrollment.student_id)
    
    # Check if course exists
    course = await get_course_by_id(db, enrollment.course_id)
    
    # Check duplicate enrollment with db constraint uq_student_course_enrollment handles this check automatically.
    # If we catch IntegrityError, we raise the appropriate exception below.
    
    # Check Capacity
    stmt = select(func.count()).select_from(models.Enrollment).where(
        and_(
            models.Enrollment.course_id == enrollment.course_id,
            models.Enrollment.status == models.EnrollmentStatus.ACTIVE
        )
    )
    result = await db.execute(stmt)
    current_count = result.scalar()
    
    if current_count >= course.capacity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course capacity reached"
        )

    try:
        db_enrollment = models.Enrollment(
            student_id=enrollment.student_id,
            course_id=enrollment.course_id,
            status=models.EnrollmentStatus.ACTIVE
        )
        db.add(db_enrollment)
        await db.commit()
        await db.refresh(db_enrollment)
        return db_enrollment
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student already enrolled in this course"
        )

async def get_enrollments(
    db: AsyncSession, 
    student_id: Optional[int] = None, 
    course_id: Optional[int] = None, 
    status_filter: Optional[str] = None
):
    query = select(models.Enrollment)
    if student_id:
        query = query.where(models.Enrollment.student_id == student_id)
    if course_id:
        query = query.where(models.Enrollment.course_id == course_id)
    if status_filter:
        query = query.where(models.Enrollment.status == status_filter)
        
    result = await db.execute(query)
    return result.scalars().all()

async def cancel_enrollment(db: AsyncSession, enrollment_id: int):
    stmt = select(models.Enrollment).where(models.Enrollment.id == enrollment_id)
    result = await db.execute(stmt)
    enrollment = result.scalar_one_or_none()
    
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
        
    enrollment.status = models.EnrollmentStatus.CANCELLED
    await db.commit()
    await db.refresh(enrollment)
    return enrollment
