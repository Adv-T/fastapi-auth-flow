
from pydantic import BaseModel, ConfigDict
import datetime

class StudentCreate(BaseModel):
    usn: str
    name: str
    branch: str
    sem: int
    phone: str
    email: str
    password: str

class requestdetails(BaseModel):
    email: str
    password: str
    
class TokenSchema(BaseModel):
    access_token: str
    refresh_token: str

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

class StudentDisplay(BaseModel):
    usn: str
    name: str
    email: str
    branch: str
    sem: int
    # For Pydantic v2
    model_config = ConfigDict(from_attributes=True)