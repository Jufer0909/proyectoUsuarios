from fastapi import APIRouter, Depends, Query
from fastapi import Depends, FastAPI, HTTPException
from typing import List, Optional, Annotated
from fastapi.responses import JSONResponse, HTMLResponse, RedirectResponse
import os #para utilizar jinja2 para poder trabajar con rutas de directorios
from fastapi.staticfiles import StaticFiles #para utilizar jinja2 para usar por ejm css o javascripts
from fastapi.templating import Jinja2Templates #para utilizar jinja2
from pydantic import BaseModel, Field
from models.models import User
from sqlalchemy.orm import Session
import schemas.schemas as schemas
import business.roles_crud as roles_crud
import business.users_crud as users_crud
from data_base.gestion_db import SessionLocal, engine
from fastapi import Request, Response, Form #necesarios apra trabajar con jinja2
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_pagination import Params, add_pagination
from routers.utilities_router import decode_token
from jose import jwt, JWTError
import httpx
import json
import requests

SECRET_KEY = "supersecreto"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
rolRouter = APIRouter()
miApp = FastAPI()
miApp.include_router(router=rolRouter)

#lo siguiente es para trabajar con jinja2
staticPath = os.path.join(os.path.dirname(__file__), '../static/') 
templatesPath = os.path.join(os.path.dirname(__file__), '../templates/') 
miApp.mount('/static', StaticFiles(directory=staticPath), 'static' )

templates = Jinja2Templates(directory = templatesPath)

@rolRouter.get('/roles')
def read_roles(request: Request, page: int = Query(1, ge=1), size: int = Query(2, ge=1, le=50), db: Session = Depends(get_db), params: Params = Depends()):
    
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    params.size = 5
    roles = roles_crud.get_roles(db, params)
    return templates.TemplateResponse('roles.html',{"request": request, "rolesList":roles.items, "page":roles.page, "size":roles.size, "pages":roles.pages})

@rolRouter.get('/roles/filters', response_class=RedirectResponse)
def read_users(request: Request, userName: str, page: int = Query(1, ge=1), size: int = Query(2, ge=1, le=50), db: Session = Depends(get_db), params: Params = Depends()):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    params.size = 5
    users = roles_crud.get_user_by_name(db, params, userName)
    return templates.TemplateResponse('users.html',{"request": request, "userList":users.items, "page":users.page, "size":users.size, "pages":users.pages, "userName":userName})

@rolRouter.get("/roles/delete", response_class=RedirectResponse)
def deleteClient(request: Request, userId: int ,userName: str, page: int = Query(1, ge=1), size: int = Query(2, ge=1, le=50), db: Session = Depends(get_db), params: Params = Depends()):
    
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    if(userId >0):
        roles_crud.delete_user(db, userId)
    params.size = 5
    users = roles_crud.get_user_by_name(db, params, userName)
    return templates.TemplateResponse('roles.html',{"request": request, "userList":users.items, "page":users.page, "size":users.size, "pages":users.pages, "userName":userName})

@rolRouter.post("/roles/addForm", response_class=RedirectResponse)
def createUser(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    return templates.TemplateResponse('rolAdd.html',{"request": request})

@rolRouter.post("/roles/add", response_class=RedirectResponse)
def createUser(request: Request, name: Annotated [str, Form()], db: Session = Depends(get_db)):
   token = request.cookies.get("access_token")
   if not token:
        return templates.TemplateResponse('login.html',{"request": request})
   try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
   except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
   mensaje = roles_crud.create_rol(db, name)
   if(mensaje[0] == "Ingreso exitoso"):
        name = ""
   return templates.TemplateResponse('rolAdd.html',{"request": request, "mensaje": mensaje, "name": name})

@rolRouter.get("/roles/updateForm", response_class=RedirectResponse)
def updateFormUser(request: Request, id: int,  db: Session = Depends(get_db)):
    rol = roles_crud.get_rol(db, id)
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})    
    return templates.TemplateResponse('rolUpdate.html',{"request": request,  "id": rol.id, "name": rol.name})

@rolRouter.post("/roles/updateRol", response_class=RedirectResponse)
def updateUser(request: Request, id: Annotated [str, Form()], name: Annotated [str, Form()], db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    mensaje = dbRol = roles_crud.update_rol(db, id, name)
    return templates.TemplateResponse('rolUpdate.html',{"request": request, "mensaje": mensaje,  "id": id, "name": name})


@rolRouter.get('/roles/rolesUser')
def roles_user(request: Request, userId: int, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    roles = roles_crud.getRolesNoPaginate(db)
    user = users_crud.get_user(db, userId)
    rolesPeruser = user.roles
    ids_roles_usuario = {rol.id for rol in user.roles}
    rolesUser = []
    for rolesList in roles:
        if rolesList.id in ids_roles_usuario:
            rolesUser.append((rolesList.name, rolesList.id, "checked"))
        else:
            rolesUser.append((rolesList.name, rolesList.id, ""))
    return templates.TemplateResponse('rolesUser.html',{"request": request, "userId": userId, "rolesUser":rolesUser})


@rolRouter.post("/roles/addRolesUser", response_class=RedirectResponse)
async def addRolesUser(request: Request, userId: Annotated [str, Form()],  size: int = Query(2, ge=1, le=50)  ,db: Session = Depends(get_db), params: Params = Depends()):
   token = request.cookies.get("access_token")
   if not token:
        return templates.TemplateResponse('login.html',{"request": request})
   try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
   except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
   #mensaje = roles_crud.create_rol(db, name)
   #if(mensaje[0] == "Ingreso exitoso"):
   #     name = ""
   
   
   
   
   form = await request.form()
   datos = dict(form)
   print("Formulario recibido:", datos)
   ids_roles = []
   for key in datos.keys():
    if key.startswith("rol"):
        # Extraemos el número (id) después del prefijo "rol"
        id_rol = key.replace("rol", "")
        ids_roles.append(int(id_rol))
   
   roles = roles_crud.getRolesNoPaginate(db)
   rolesUser = []
   for rolesList in roles:
        if rolesList.id in ids_roles:
            rolesUser.append((rolesList.name, rolesList.id, "checked"))
        else:
            rolesUser.append((rolesList.name, rolesList.id, ""))
            
   user = users_crud.get_user(db, userId)
   rolesDB = roles_crud.get_rols(db, ids_roles)
   user.roles = rolesDB
   db.commit()
   db.refresh(user)
   mensaje = []
   mensaje.append("Registro exitoso")
   
   return templates.TemplateResponse('rolesUser.html',{"request": request, "userId": userId, "rolesUser":rolesUser, "mensaje": mensaje})



add_pagination(miApp)