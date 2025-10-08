from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles #para utilizar jinja2 para usar por ejm css o javascripts
from fastapi.templating import Jinja2Templates #para utilizar jinja2
import os #para utilizar jinja2 para poder trabajar con rutas de directorios
from fastapi import Request, Response, Form #necesarios apra trabajar con jinja2
from sqlalchemy.orm import Session
from models import models
from schemas import schemas
from routers.user_router import userRouter
from routers.utilities_router import utilitiesRouter
from routers.rol_router import rolRouter
from data_base.gestion_db import SessionLocal, engine
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_pagination import Params, add_pagination

models.Base.metadata.create_all(bind=engine)
miApp = FastAPI()

miApp.include_router(router=userRouter)
miApp.include_router(router=utilitiesRouter)
miApp.include_router(router=rolRouter)

#lo siguiente es para trabajar con jinja2
staticPath = os.path.join(os.path.dirname(__file__), 'static/') 
miApp.mount('/src/static', StaticFiles(directory=staticPath), 'static' )

add_pagination(miApp)
        