from sqlalchemy.orm import Session
from schemas import schemas
from models import models
from fastapi import HTTPException
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import and_
import datetime

mensaje = []

def get_rol(db: Session, rol_id: int):
    return db.query(models.Roles).filter(models.Roles.id == rol_id).first()

def get_rols(db: Session, ids_roles: list[int]):
    return db.query(models.Roles).filter(models.Roles.id.in_(ids_roles)).all()
    #return db.query(models.Roles).filter(models.Roles.id == rol_id).first()

def get_user_by_name(db: Session, params: Params, name: str):
    paginated_data = paginate(db.query(models.Roles).filter(models.Roles.name.ilike (f"%{name}%")).order_by(models.Roles.createdAt), params)
    if (name == ""):
        paginated_data = paginate(db.query(models.Roles).order_by(models.Roles.createdAt), params)
    return paginated_data

def get_rol_by_nameANDpassword(db: Session, name: str, password: str):
    rol = None
    rol = db.query(models.Roles).filter(and_(models.Roles.name == name)).first()
    return rol

def get_roles(db: Session, params: Params):
    paginated_data = paginate(db.query(models.Roles).order_by(models.Roles.createdAt), params)
    return paginated_data

def getRolesNoPaginate(db: Session):
    data = db.query(models.Roles).order_by(models.Roles.createdAt)
    return data

def delete_user(db: Session, rolId: int):
    db_rol = db.query(models.Roles).filter(models.Roles.id == rolId).first()
    if db_rol is None:
        return False
    db.delete(db_rol)
    db.commit()
    return True

def userDataValidate(name: str):
    mensaje.clear()
    if(name == ""):
        mensaje.append("Debe ingresar un nombre")
    return mensaje    

def create_rol(db: Session, name: str):
    rol = models.Roles(name= name, is_active= True, createdAt= datetime.datetime.now())
    mensaje = userDataValidate(name)
    if(not mensaje):
        db.add(rol)
        db.commit()
        db.refresh(rol)
        mensaje.append("Ingreso exitoso")
    return mensaje

def update_rol(db: Session, rolId: int, name: str):
    mensaje = userDataValidate(name)
    if (not mensaje):
        db_rol = db.query(models.Roles).filter(models.Roles.id == rolId).first()
        db_rol.name = name
        db.commit()
        db.refresh(db_rol)
        mensaje.append("Actualización exitosa")
    return mensaje    

