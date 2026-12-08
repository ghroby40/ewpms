import hashlib, secrets, uuid
from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash
from .config import settings
passwords = PasswordHash.recommended()
def hash_password(password: str) -> str: return passwords.hash(password)
def verify_password(password: str, hashed: str) -> bool:
    try: return passwords.verify(password, hashed)
    except Exception: return False
def digest(value: str) -> str: return hashlib.sha256(value.encode()).hexdigest()
def opaque_token() -> str: return secrets.token_urlsafe(48)
def new_session_id() -> str: return str(uuid.uuid4())
def access_token(user_id: int, role: str, session_id: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "role": role, "sid": session_id, "iat": now,
               "exp": now + timedelta(minutes=settings.access_token_minutes), "jti": str(uuid.uuid4())}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
def decode_access(token: str):
    return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm], options={"require": ["exp","iat","sub","sid","jti"]})
