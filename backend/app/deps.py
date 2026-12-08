import hmac
from datetime import datetime,timezone
from urllib.parse import urlsplit
from fastapi import Depends,HTTPException,Request
from sqlalchemy.orm import Session as DBSession
from .database import get_db
from .models import User,Session
from .security import decode_access,digest
from .config import settings
def current_user(request:Request,db:DBSession=Depends(get_db)):
 token=request.cookies.get("ewpms_access")
 if not token: raise HTTPException(status_code=401,detail="Authentication required")
 try: claims=decode_access(token)
 except Exception: raise HTTPException(status_code=401,detail="Invalid or expired session")
 sess=db.get(Session,claims["sid"]); user=db.get(User,int(claims["sub"]))
 if not sess or sess.revoked_at or not user or not user.is_active: raise HTTPException(status_code=401,detail="Session is no longer valid")
 expires=sess.expires_at
 if expires.tzinfo is None: expires=expires.replace(tzinfo=timezone.utc)
 if expires<=datetime.now(timezone.utc): raise HTTPException(status_code=401,detail="Session has expired")
 return user
def require_roles(*roles):
 def checker(user:User=Depends(current_user)):
  if user.role not in roles: raise HTTPException(status_code=403,detail="Insufficient permissions")
  return user
 return checker
def require_csrf(request:Request,db:DBSession=Depends(get_db)):
 origin=request.headers.get("origin")
 if origin:
  origin_parts=urlsplit(origin)
  request_host=request.headers.get("host","")
  same_origin=origin_parts.netloc.lower()==request_host.lower() and origin_parts.scheme in {"http","https"}
  if not same_origin and origin not in settings.origins:
   raise HTTPException(status_code=403,detail="Untrusted origin")
 csrf=request.cookies.get("ewpms_csrf"); header=request.headers.get("x-csrf-token"); raw=request.cookies.get("ewpms_refresh")
 if not csrf or not header or not hmac.compare_digest(csrf,header) or not raw: raise HTTPException(status_code=403,detail="CSRF validation failed")
 sess=db.query(Session).filter(Session.refresh_hash==digest(raw),Session.revoked_at.is_(None)).first()
 if not sess or not hmac.compare_digest(sess.csrf_hash,digest(csrf)): raise HTTPException(status_code=403,detail="CSRF session mismatch")
