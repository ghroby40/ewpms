from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field,field_validator
from sqlalchemy.orm import Session as DBSession
from .database import get_db
from .deps import current_user,require_csrf
from .models import User,AuditEvent,Session
from .security import hash_password
from .schemas import normalize_email

router=APIRouter(prefix="/api/users",tags=["user administration"])
ROLES={"head","department_manager","engineer","contractor","consultant"}

class UserCreate(BaseModel):
 email:str
 full_name:str=Field(min_length=2,max_length=160)
 password:str=Field(min_length=12,max_length=128)
 role:str

 @field_validator("email")
 @classmethod
 def validate_email(cls,value):
  return normalize_email(value)

class UserUpdate(BaseModel):
 full_name:str|None=Field(default=None,min_length=2,max_length=160)
 role:str|None=None
 is_active:bool|None=None

def admin(user):
 if user.role!="head": raise HTTPException(status_code=403,detail="Only the head role can administer users")
 return user
def view(user):
 return {"id":user.id,"email":user.email,"full_name":user.full_name,"role":user.role,"is_active":user.is_active}
@router.get("")
def list_users(actor:User=Depends(current_user),db:DBSession=Depends(get_db)):
 admin(actor)
 return [view(u) for u in db.query(User).order_by(User.id.asc()).all()]
@router.post("",status_code=201,dependencies=[Depends(require_csrf)])
def create_user(data:UserCreate,actor:User=Depends(current_user),db:DBSession=Depends(get_db)):
 admin(actor)
 email=data.email
 if data.role not in ROLES: raise HTTPException(status_code=422,detail="Unknown role")
 if db.query(User).filter(User.email==email).first(): raise HTTPException(status_code=409,detail="Email already exists")
 user=User(email=email,full_name=data.full_name.strip(),password_hash=hash_password(data.password),role=data.role,is_active=True)
 db.add(user); db.flush(); db.add(AuditEvent(user_id=actor.id,action="user_created",detail=f"user_id={user.id};role={user.role}")); db.commit(); db.refresh(user)
 return view(user)
@router.patch("/{user_id}",dependencies=[Depends(require_csrf)])
def update_user(user_id:int,data:UserUpdate,actor:User=Depends(current_user),db:DBSession=Depends(get_db)):
 admin(actor)
 user=db.get(User,user_id)
 if not user: raise HTTPException(status_code=404,detail="User not found")
 if data.role is not None and data.role not in ROLES: raise HTTPException(status_code=422,detail="Unknown role")
 if user.id==actor.id and data.is_active is False: raise HTTPException(status_code=400,detail="You cannot deactivate your own account")
 next_role=data.role if data.role is not None else user.role
 next_active=data.is_active if data.is_active is not None else user.is_active
 if user.role=="head" and user.is_active and (next_role!="head" or not next_active):
  remaining=db.query(User).filter(User.role=="head",User.is_active.is_(True),User.id!=user.id).count()
  if remaining==0: raise HTTPException(status_code=400,detail="Cannot deactivate or demote the last active head account")
 if data.full_name is not None: user.full_name=data.full_name.strip()
 if data.role is not None: user.role=data.role
 if data.is_active is not None: user.is_active=data.is_active
 if data.role is not None or data.is_active is False:
  for sess in db.query(Session).filter(Session.user_id==user.id,Session.revoked_at.is_(None)).all(): sess.revoked_at=datetime.now(timezone.utc)
 db.add(AuditEvent(user_id=actor.id,action="user_updated",detail=f"user_id={user.id}")); db.commit(); db.refresh(user)
 return view(user)
