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
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_pagination import Params, add_pagination
from jose import jwt
from datetime import datetime, timedelta

SECRET_KEY = "supersecreto"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
utilitiesRouter = APIRouter()
miApp = FastAPI()
miApp.include_router(router=utilitiesRouter)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/utilities/token")

#lo siguiente es para trabajar con jinja2
staticPath = os.path.join(os.path.dirname(__file__), '../static/') 
templatesPath = os.path.join(os.path.dirname(__file__), '../templates/') 
miApp.mount('/static', StaticFiles(directory=staticPath), 'static' )

templates = Jinja2Templates(directory = templatesPath)

@utilitiesRouter.post("/utilities/login")
def login(request: Request, userName: Annotated [str, Form()], contrasena: Annotated [str, Form()], db: Session = Depends(get_db), params: Params = Depends()):
    mensaje, user = users_crud.validate_user_password(db, userName, contrasena)
    if(mensaje[0] == "Correcto"):
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        token_data = {"sub": userName, "exp": expire}
        token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)
        response = RedirectResponse(url="/users", status_code=303)
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            max_age=1800,  # 30 minutos
            secure=False   # cambia a True si usas HTTPS
        )
        params.size = 5
        users = users_crud.get_users(db, params)
        return response
        #return templates.TemplateResponse('users.html',{"request": request, "userList":users.items, "page":users.page, "size":users.size, "pages":users.pages})
    else:
        return templates.TemplateResponse('login.html',{"request": request, "mensaje": mensaje, "name": userName, "password": contrasena})



#@utilitiesRouter.post("/utilities/token")
#def login(userName: str, contrasena: str, db: Session = Depends(get_db)):
#        user = users_crud.get_user_by_nameANDpassword(db, userName, contrasena)
#        token = encode_token({"username": user.name, "email": user.email})
#        return {"access_token": token}


#@utilitiesRouter.post("/utilities/authenticationValidation")
#def authenticationValidation(request: Request, userName: Annotated [str, Form()], contrasena: Annotated [str, Form()], db: Session = Depends(get_db), params: Params = Depends()):
#    mensaje, user = users_crud.validate_user_password(db, userName, contrasena)
#    if(mensaje[0] == "Correcto"):
#        token = login(userName, contrasena, db)
#        print(f"EL TOKENNNN ES-->{token}")
#        params.size = 5
#        users = users_crud.get_users(db, params)
#        return templates.TemplateResponse('users.html',{"request": request, "userList":users.items, "page":users.page, "size":users.size, "pages":users.pages})
#    else:
#        return templates.TemplateResponse('login.html',{"request": request, "mensaje": mensaje, "name": userName, "password": contrasena})

def encode_token(payload: dict) -> str:
    token = jwt.encode(payload, "my-secret", algorithm="HS256")
    return token

def decode_token(token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_db), params: Params = Depends()) -> dict:
    data = jwt.decode(token, "my-secret", algorithms=["HS256"])
    params.size = 5
    user = users = users_crud.get_user_by_name(db, params, data["username"])
    return user

@utilitiesRouter.get("/utilities/login", response_class=RedirectResponse)
def authorizationFormUser(request: Request,  db: Session = Depends(get_db)):
    response = RedirectResponse(url="/utilities/login", status_code=303)
    response.delete_cookie("access_token")
    return templates.TemplateResponse('login.html',{"request": request})


@utilitiesRouter.get("/utilities/loginForm", response_class=RedirectResponse)
def loginForm(request: Request,  db: Session = Depends(get_db)):
    response = RedirectResponse(url="/utilities/login", status_code=303)
    response.delete_cookie("access_token")
    return response

@utilitiesRouter.post("/utilities/authentication", response_class=RedirectResponse)
def authentication(request: Request, userName: Annotated [str, Form()], contraseña: Annotated [str, Form()], db: Session = Depends(get_db)):
   name = userName
   password = contraseña
   mensaje = ["juan"]
   #mensaje = users_crud.create_user(db, name, email, password)
   #if(mensaje[0] == "Ingreso exitoso"):
        #name = ""
        #email = ""
        #password = ""   
   return templates.TemplateResponse('login.html',{"request": request, "mensaje": mensaje, "name": name, "password": password})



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
