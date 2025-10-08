from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
        
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    name: str
    email: str
    password: str

class User(BaseModel):
    id: int
    name: str
    email: str
    password: str
    is_active: bool
    createdAt: datetime
    class Config:
        from_attributes = True
        
        
class RolBase(BaseModel):
    name: str

class RolCreate(UserBase):
    name: str

class Rol(BaseModel):
    id: int
    name: str
    is_active: bool
    createdAt: datetime
    class Config:
        from_attributes = True
    