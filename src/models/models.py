from sqlalchemy import Column, Boolean, ForeignKey, Integer, String, Text, DateTime, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from data_base.gestion_db import Base

user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True)
)

class User(Base):
    __tablename__ = "users"
    id = Column (Integer(), primary_key=True, index=True, autoincrement=True)
    name = Column (String(60), nullable=False, unique=False, index=True)
    email = Column (String(50), nullable=False, unique=True, index=True)
    password = Column (String)
    is_active = Column (Boolean, default=True)
    createdAt = Column (DateTime(timezone=True), default=datetime.now())
    
# relación muchos a muchos
    roles = relationship("Roles", secondary=user_roles, back_populates="users")    

class Roles(Base):
    __tablename__ = "roles"
    id = Column (Integer(), primary_key=True, index=True, autoincrement=True)
    name = Column (String(60), nullable=False, unique=False, index=True)
    is_active = Column (Boolean, default=True)
    createdAt = Column (DateTime(timezone=True), default=datetime.now())
    
# relación muchos a muchos
    users = relationship("User", secondary=user_roles, back_populates="roles")