from pydantic import BaseModel, EmailStr, Field
class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)
class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
