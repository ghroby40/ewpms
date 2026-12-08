from pydantic import ValidationError
from app.schemas import LoginIn, UserOut
from app.user_admin import UserCreate

def test_local_admin_email_is_accepted_for_login():
    model = LoginIn(email="admin@ewpms.local", password="temporary-password")
    assert model.email == "admin@ewpms.local"

def test_local_email_is_normalized():
    model = LoginIn(email=" ADMIN@EWPMS.LOCAL ", password="temporary-password")
    assert model.email == "admin@ewpms.local"

def test_local_email_is_allowed_for_user_creation():
    model = UserCreate(
        email="admin@ewpms.local",
        full_name="مدير النظام",
        password="a-strong-temporary-password",
        role="head",
    )
    assert model.email == "admin@ewpms.local"

def test_invalid_email_shape_is_rejected():
    try:
        LoginIn(email="not-an-email", password="temporary-password")
    except ValidationError:
        return
    raise AssertionError("Invalid email was accepted")
