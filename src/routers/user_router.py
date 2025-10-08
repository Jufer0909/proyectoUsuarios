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
        
userRouter = APIRouter()
miApp = FastAPI()
miApp.include_router(router=userRouter)

#lo siguiente es para trabajar con jinja2
staticPath = os.path.join(os.path.dirname(__file__), '../static/') 
templatesPath = os.path.join(os.path.dirname(__file__), '../templates/') 
miApp.mount('/static', StaticFiles(directory=staticPath), 'static' )

templates = Jinja2Templates(directory = templatesPath)

@userRouter.get('/users')
def read_users(request: Request, page: int = Query(1, ge=1), size: int = Query(2, ge=1, le=50), db: Session = Depends(get_db), params: Params = Depends()):
    
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    params.size = 5
    users = users_crud.get_users(db, params)
    return templates.TemplateResponse('users.html',{"request": request, "userList":users.items, "page":users.page, "size":users.size, "pages":users.pages})


@userRouter.get('/users/filters', response_class=RedirectResponse)
def read_users(request: Request, userName: str, page: int = Query(1, ge=1), size: int = Query(2, ge=1, le=50), db: Session = Depends(get_db), params: Params = Depends()):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    params.size = 5
    users = users_crud.get_user_by_name(db, params, userName)
    return templates.TemplateResponse('users.html',{"request": request, "userList":users.items, "page":users.page, "size":users.size, "pages":users.pages, "userName":userName})

@userRouter.get("/users/delete", response_class=RedirectResponse)
def deleteClient(request: Request, userId: int ,userName: str, page: int = Query(1, ge=1), size: int = Query(2, ge=1, le=50), db: Session = Depends(get_db), params: Params = Depends()):
    
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    if(userId >0):
        users_crud.delete_user(db, userId)
    params.size = 5
    users = users_crud.get_user_by_name(db, params, userName)
    return templates.TemplateResponse('users.html',{"request": request, "userList":users.items, "page":users.page, "size":users.size, "pages":users.pages, "userName":userName})

@userRouter.post("/users/addForm", response_class=RedirectResponse)
def createUser(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    return templates.TemplateResponse('userAdd.html',{"request": request})

@userRouter.post("/users/add", response_class=RedirectResponse)
def createUser(request: Request, userName: Annotated [str, Form()], email: Annotated [str, Form()], password: Annotated [str, Form()], db: Session = Depends(get_db)):
   token = request.cookies.get("access_token")
   if not token:
        return templates.TemplateResponse('login.html',{"request": request})
   try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
   except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
   name = userName
   mensaje = users_crud.create_user(db, name, email, password)
   if(mensaje[0] == "Ingreso exitoso"):
        name = ""
        email = ""
        password = ""   
   return templates.TemplateResponse('userAdd.html',{"request": request, "mensaje": mensaje, "name": name, "email": email, "password": password})

@userRouter.get("/users/updateForm", response_class=RedirectResponse)
def updateFormUser(request: Request, userId: int,  db: Session = Depends(get_db)):
    user = users_crud.get_user(db, userId)
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})    
    return templates.TemplateResponse('userUpdate.html',{"request": request,  "userId": userId, "name": user.name, "email": user.email, "password": user.password})

@userRouter.post("/users/updateUser", response_class=RedirectResponse)
def updateUser(request: Request, userId: Annotated [str, Form()], userName: Annotated [str, Form()], email: Annotated [str, Form()], password: Annotated [str, Form()], db: Session = Depends(get_db)):    
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse('login.html',{"request": request})
    try:
        data_user = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return templates.TemplateResponse('login.html',{"request": request})
    mensaje = dbUser = users_crud.update_user(db, userId, userName, email, password)
    return templates.TemplateResponse('userUpdate.html',{"request": request, "mensaje": mensaje,  "userId": userId, "name": userName, "email": email, "password": password})

@userRouter.get("/users/trm", response_class=HTMLResponse)
async def read_trm(request: Request):
    API_URL = "https://www.datos.gov.co/resource/32sa-8pi3.json"
    # consumimos la API con un límite de 10 registros, ordenados por fecha descendente
    async with httpx.AsyncClient() as client:
        #response = await client.get(API_URL, params=params)
        response = requests.get(API_URL)
        #data = response.json()
        try:
            data = response.json()   # convierte a Python directamente
        except:
            data = json.loads(response.text)
            
        ultimos_10 = data[:10]
        return templates.TemplateResponse("trm.html", {"request": request, "data": ultimos_10})

@userRouter.get("/users/universidades", response_class=HTMLResponse)
async def read_universidades(request: Request):
    API_URL = "http://universities.hipolabs.com/search?country=Colombia"
    # consumimos la API con un límite de 10 registros, ordenados por fecha descendente
    async with httpx.AsyncClient() as client:
        #response = await client.get(API_URL, params=params)
        response = requests.get(API_URL)
        #data = response.json()
        try:
            data = response.json()   # convierte a Python directamente
            print(f"el resultado es {data}")
        except:
            data = json.loads(response.text)
            
        ultimos_10 = data[:10]
        return templates.TemplateResponse("universidades.html", {"request": request, "data": ultimos_10})

add_pagination(miApp)

'''CARGA BIEN UN HTML
@userRouter.get('/page')
def read_users(request: Request):
    #return templates.TemplateResponse('users.html',{"request": request})  FUNCIONA BIEN
    return templates.TemplateResponse('users.html',{"request": request})
'''
'''EL QUE ESTA FUNCIONANDO
@userRouter.get("/users/", response_model=list[schemas.User])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    users = users_crud.get_users(db, skip=skip, limit=limit)
    return users
'''



'''
################## METODO GET
#@miApp.get('/')
@miApp.get('/', response_class=HTMLResponse)# estamos indicando que el GET va a responder con el response_class todo el HTML
#def home():
def home(request: Request):
    #return "hola mundo feliz y pleno"
    return templates.TemplateResponse('index.html', {'request': request, "clientsList": clients, 'message': 'welcome'}) #cuando usamos
                                 #jinja2 ya devolvemos una plantilla usando la variable templates que definiimos
                                 #arriba,  aqui indicamos el archivo HTML que vamos a llamar
'''
