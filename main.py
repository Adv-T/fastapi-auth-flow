# main.py

from dotenv import load_dotenv
load_dotenv()

import schemas
import models
from models import Student, TokenTable
from database import Base, engine, SessionLocal
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from auth_bearer import JWTBearer
from utils import create_access_token, create_refresh_token, verify_password, get_hashed_password, decode_access_token
from typing import List
from datetime import datetime, timedelta

import os
load_dotenv()
ALLOWED_EMAIL_DOMAIN = os.getenv("ALLOWED_EMAIL_DOMAIN")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI(title="Student API")


@app.post("/register", status_code=status.HTTP_201_CREATED, tags=["Authentication"])
def register_student(student_data: schemas.StudentCreate, db: Session = Depends(get_db)):

    if not student_data.email.endswith(f"@{ALLOWED_EMAIL_DOMAIN}"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration is only allowed with a @{ALLOWED_EMAIL_DOMAIN} email address."
        )
    
    existing_student = db.query(Student).filter((Student.usn == student_data.usn) | (Student.email == student_data.email)).first()
    if existing_student:
        raise HTTPException(status_code=400, detail="Student with this USN or email already exists.")

    encrypted_password = get_hashed_password(student_data.password)
    new_student = Student(
        usn=student_data.usn,
        name=student_data.name,
        branch=student_data.branch,
        sem=student_data.sem,
        phone=student_data.phone,
        email=student_data.email,
        password=encrypted_password
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return {"message": "Student registered successfully"}

@app.post('/login', response_model=schemas.TokenSchema, tags=["Authentication"])
def login(request: schemas.requestdetails, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.email == request.email).first()
    if not student or not verify_password(request.password, student.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    
    access_token = create_access_token(subject=student.usn)
    refresh_token = create_refresh_token(subject=student.usn)

    token_db = TokenTable(usn=student.usn, access_token=access_token, refresh_token=refresh_token, status=True)
    db.add(token_db)
    db.commit()
    db.refresh(token_db)
    return {"access_token": access_token, "refresh_token": refresh_token}
    
@app.get('/getstudents', response_model=List[schemas.StudentDisplay], tags=["Students"], dependencies=[Depends(JWTBearer())])
def get_students(db: Session = Depends(get_db)):
    students = db.query(Student).all()
    return students
    
@app.post('/change-password', tags=["Student"])
def change_password(request: schemas.PasswordChange, db: Session = Depends(get_db), token: str = Depends(JWTBearer())):
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    student_usn = payload.get("sub")
    student = db.query(Student).filter(Student.usn == student_usn).first()

    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    if not verify_password(request.old_password, student.password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid old password")

    encrypted_password = get_hashed_password(request.new_password)
    student.password = encrypted_password
    db.commit()
    return {"message": "Password changed successfully"}

@app.post('/logout', tags=["Authentication"])
def logout(db: Session = Depends(get_db), token: str = Depends(JWTBearer())):
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    student_usn = payload.get("sub")
    token_record = db.query(TokenTable).filter(TokenTable.usn == student_usn, TokenTable.access_token == token).first()
    
    if token_record:
        token_record.status = False
        db.add(token_record)
        db.commit()

    return {"message": "Logout successful"}