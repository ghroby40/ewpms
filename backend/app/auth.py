import hmac, secrets
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session as DBSession
from .config import settings
from .database import get_db
from .deps import current_user, require_csrf
from .models import User, Session, AuditEvent
from .schemas import LoginIn, UserOut
from .security import access_token, digest, hash_password, opaque_token, verify_password, new_session_id
router = APIRouter(prefix="/api/auth", tags=["authentication"])
ACCESS="ewpms_access"; REFRESH="ewpms_refresh"; CSRF="ewpms_csrf"
def cookie(response, name, value, max_age, httponly):
    response.set_cookie(name, value, max_age=max_age, httponly=httponly, secure=settings.cookie_secure,
                        samesite=settings.cookie_samesite, path="/")
def clear(response):
    for name in (ACCESS, REFRESH, CSRF):
        response.delete_cookie(name, path="/", secure=settings.cookie_secure, httponly=name != CSRF, samesite=settings.cookie_samesite)
def issue(response, user, sess, refresh, csrf):
    cookie(response, ACCESS, access_token(user.id,user.role,sess.id), settings.access_token_minutes*60, True)
    cookie(response, REFRESH, refresh, settings.refresh_token_days*86400, True)
    cookie(response, CSRF, csrf, settings.refresh_token_days*86400, False)
@router.post("/login")
def login(data: LoginIn, response: Response, db: DBSession=Depends(get_db)):
    user=db.query(User).filter(User.email==data.email.lower()).first()
    if not user or not verify_password(data.password,user.password_hash) or not user.is_active:
        db.add(AuditEvent(user_id=user.id if user else None, action="login_failed"))
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid email or password")
    refresh, csrf, sid = opaque_token(), opaque_token(), new_session_id()
    sess=Session(id=sid,user_id=user.id,refresh_hash=digest(refresh),csrf_hash=digest(csrf),
                 expires_at=datetime.now(timezone.utc)+timedelta(days=settings.refresh_token_days))
    db.add(sess); db.add(AuditEvent(user_id=user.id,action="login")); db.commit()
    issue(response,user,sess,refresh,csrf)
    return {"user":UserOut.model_validate(user, from_attributes=True)}
@router.post("/refresh", dependencies=[Depends(require_csrf)])
def refresh(request: Request, response: Response, db: DBSession=Depends(get_db)):
    raw=request.cookies.get(REFRESH)
    if not raw: clear(response); raise HTTPException(status_code=401,detail="Refresh session missing")
    candidates=db.query(Session).filter(Session.revoked_at.is_(None)).all()
    sess=next((s for s in candidates if hmac.compare_digest(s.refresh_hash,digest(raw))),None)
    if not sess or sess.expires_at.replace(tzinfo=timezone.utc) <= datetime.now(timezone.utc):
        clear(response); raise HTTPException(status_code=401,detail="Refresh session invalid")
    user=db.get(User,sess.user_id)
    if not user or not user.is_active:
        sess.revoked_at=datetime.now(timezone.utc); db.commit(); clear(response)
        raise HTTPException(status_code=401,detail="Account inactive")
    new_refresh,new_csrf=opaque_token(),opaque_token()
    sess.refresh_hash=digest(new_refresh); sess.csrf_hash=digest(new_csrf)
    db.commit(); issue(response,user,sess,new_refresh,new_csrf)
    return {"user":UserOut.model_validate(user,from_attributes=True)}
@router.post("/logout", dependencies=[Depends(require_csrf)])
def logout(request: Request, response: Response, db: DBSession=Depends(get_db)):
    raw=request.cookies.get(REFRESH)
    if raw:
        for sess in db.query(Session).filter(Session.revoked_at.is_(None)).all():
            if hmac.compare_digest(sess.refresh_hash,digest(raw)):
                sess.revoked_at=datetime.now(timezone.utc); db.add(AuditEvent(user_id=sess.user_id,action="logout"))
        db.commit()
    clear(response); return {"ok":True}
@router.get("/me")
def me(user: User=Depends(current_user)): return UserOut.model_validate(user,from_attributes=True)
@router.post("/change-password", dependencies=[Depends(require_csrf)])
def change_password(payload: dict, request: Request, user: User=Depends(current_user), db: DBSession=Depends(get_db)):
    old=payload.get("current_password",""); new=payload.get("new_password","")
    if not verify_password(old,user.password_hash): raise HTTPException(status_code=400,detail="Current password is incorrect")
    if not isinstance(new,str) or len(new)<12 or len(new)>128: raise HTTPException(status_code=422,detail="New password must be 12-128 characters")
    user.password_hash=hash_password(new)
    for sess in db.query(Session).filter(Session.user_id==user.id,Session.revoked_at.is_(None)).all():
        sess.revoked_at=datetime.now(timezone.utc)
    db.add(AuditEvent(user_id=user.id,action="password_changed")); db.commit()
    clear_response = Response(status_code=204)
    return {"ok":True,"message":"Password changed; sign in again"}
