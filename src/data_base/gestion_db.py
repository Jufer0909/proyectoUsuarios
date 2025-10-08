from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

#engine = create_engine('postgresql://postgres:MiNacho0909@localhost:5432/gestionUsuarios')
engine = create_engine('postgresql://postgres:MiNacho0909@gestionusuarios.cozcymwsuw0r.us-east-1.rds.amazonaws.com:5432/gestionusuarios')

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()