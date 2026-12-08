from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI,Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .config import settings
from .database import Base,engine,SessionLocal
from .models import User
from .security import hash_password
from .auth import router as auth_router
from .user_admin import router as users_router
from .projects import router as projects_router
from .seed_projects import seed_initial_projects

@asynccontextmanager
async def lifespan(app):
 Base.metadata.create_all(bind=engine)
 db=SessionLocal()
 try:
  if settings.bootstrap_admin_email and settings.bootstrap_admin_password:
   if not db.query(User).filter(User.email==settings.bootstrap_admin_email.lower()).first():
    db.add(User(email=settings.bootstrap_admin_email.lower(),full_name="System Administrator",password_hash=hash_password(settings.bootstrap_admin_password),role="head"))
    db.commit()
  imported=seed_initial_projects(db)
  if imported:
   print(f"EWPMS: imported {imported} executive project records into an empty register.")
 finally:
  db.close()
 yield

app=FastAPI(title="EWPMS API",version="1.2.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=settings.origins,allow_credentials=True,allow_methods=["GET","POST","PATCH","DELETE"],allow_headers=["Content-Type","X-CSRF-Token"])
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(projects_router)

@app.get("/health")
def health(): return {"status":"ok"}

# Serve the compiled Arabic web application from the same origin as the API.
static_dir=Path(__file__).parent/"static"
if static_dir.is_dir():
 app.mount("/",StaticFiles(directory=static_dir,html=True),name="frontend")
