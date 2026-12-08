import re
from pydantic import BaseModel, Field, field_validator

_EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*$")

def normalize_email(value: str) -> str:
    value = value.strip().lower()
    if len(value) > 255 or not _EMAIL_RE.fullmatch(value):
        raise ValueError("Enter a valid email address")
    if ".." in value.split("@", 1)[0]:
        raise ValueError("Enter a valid email address")
    return value

class LoginIn(BaseModel):
    email: str
    password: str = Field(min_length=1, max_length=256)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        return normalize_email(value)

class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
