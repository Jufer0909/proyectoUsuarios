from sqlalchemy.orm import Session
from schemas import schemas
from models import models
from fastapi import HTTPException
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
import datetime

mensaje = []

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_name(db: Session, params: Params, name: str):
    paginated_data = paginate(db.query(models.User).filter(models.User.name.ilike (f"%{name}%")).order_by(models.User.createdAt), params)
    if (name == ""):
        paginated_data = paginate(db.query(models.User).order_by(models.User.createdAt), params)
    return paginated_data

def get_users(db: Session, params: Params):
    paginated_data = paginate(db.query(models.User).order_by(models.User.createdAt), params)
    return paginated_data


def delete_user(db: Session, userId: int):
    db_user = db.query(models.User).filter(models.User.id == userId).first()
    if db_user is None:
        return False
    db.delete(db_user)
    db.commit()
    return True    

def userDataValidate(name: str, email: str, password: str):
    validation = True
    mensaje.clear()
    if(name == ""):
        mensaje.append("Debe ingresar un nombre")
        validation = False        
        
    if(email == ""):
        mensaje.append("Debe ingresar el correo electronico")
        validation = False
    
    if(password == ""):
        mensaje.append("Debe ingresar la contraseña")
        validation = False
    return validation
    

def create_user(db: Session, name: str, email: str, password: str):
    user = models.User(name= name, email= email, password= password, is_active= True, createdAt= datetime.datetime.now())    
    validation = userDataValidate(name, email, password)
    if(validation == True):
        db.add(user)
        db.commit()
        db.refresh(user)
        mensaje.append("Ingreso exitoso")
    return mensaje

def update_user(db: Session, userId: int, name: str, email: str, password: str):
    validation = userDataValidate(name, email, password)
    if (validation):
        db_user = db.query(models.User).filter(models.User.id == userId).first()
        db_user.name = name
        db_user.email = email
        db_user.password = password
        db.commit()
        db.refresh(db_user)
        mensaje.append("Actualización exitosa")
    return mensaje