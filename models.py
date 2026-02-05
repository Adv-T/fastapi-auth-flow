from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from database import Base
import datetime

class Student(Base):
    __tablename__ = "students"

    usn = Column(String, primary_key=True)
    name = Column(String(50), nullable=False)
    branch = Column(String(50), nullable=False)
    sem = Column(Integer, nullable=False)
    phone = Column(String(10), nullable=False)
    email = Column(String(50), nullable=False)
    password = Column(String(60), nullable=False)

class TokenTable(Base):
    __tablename__ = "token"
    usn = Column(String, ForeignKey("students.usn"), nullable=False)
    access_token = Column(String(450), primary_key=True)
    refresh_token = Column(String(450),nullable=False)
    status = Column(Boolean)
    created_date = Column(DateTime, default=datetime.datetime.now)





    