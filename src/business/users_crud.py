from sqlalchemy.orm import Session
from schemas import schemas
from models import models
from fastapi import HTTPException
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import and_
import datetime

mensaje = []

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_name(db: Session, params: Params, name: str):
    paginated_data = paginate(db.query(models.User).filter(models.User.name.ilike (f"%{name}%")).order_by(models.User.createdAt), params)
    if (name == ""):
        paginated_data = paginate(db.query(models.User).order_by(models.User.createdAt), params)
    return paginated_data


def get_user_by_nameANDpassword(db: Session, name: str, password: str):
    user = None
    user = db.query(models.User).filter(and_(models.User.name == name, models.User.password == password)).first()    
    return user




def validate_user_password(db: Session, name: str, password: str):
    mensaje = userDataValidate(name, "", password, 2)
    user_validate = None
    if (not mensaje):
        user_validate = db.query(models.User).filter(and_(models.User.name == name, models.User.password == password)).first()
        if user_validate is None:
            mensaje.append("Ingrese un usuario o contraseña correctos")
        else:
            mensaje.append("Correcto")    
    return mensaje, user_validate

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

#validate_type  1: validar todos los param, 2: validar solo usuario y password

def userDataValidate(name: str, email: str, password: str, validate_type: int):
    mensaje.clear()

    if(name == ""):
        mensaje.append("Debe ingresar un nombre")
        
    if(validate_type == 1):
        if(email == ""):
            mensaje.append("Debe ingresar el correo electronico")
    
    if(password == ""):
        mensaje.append("Debe ingresar la contraseña")
    return mensaje
    

def create_user(db: Session, name: str, email: str, password: str):
    user = models.User(name= name, email= email, password= password, is_active= True, createdAt= datetime.datetime.now())    
    mensaje = userDataValidate(name, email, password, 1)
    if(not mensaje):
        db.add(user)
        db.commit()
        db.refresh(user)
        mensaje.append("Ingreso exitoso")
    return mensaje

def update_user(db: Session, userId: int, name: str, email: str, password: str):
    mensaje = userDataValidate(name, email, password, 1)
    if (not mensaje):
        db_user = db.query(models.User).filter(models.User.id == userId).first()
        db_user.name = name
        db_user.email = email
        db_user.password = password
        db.commit()
        db.refresh(db_user)
        mensaje.append("Actualización exitosa")
    return mensaje    