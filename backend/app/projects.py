from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session as DBSession
from .database import get_db
from .deps import current_user, require_csrf
from .models import Project, User

router = APIRouter(prefix="/api", tags=["projects"])
STAFF_ROLES = ("head", "department_manager", "engineer")
UNKNOWN_PROGRESS_MARKER = "نسبة التنفيذ غير واردة في سجل المتابعة التنفيذي"

class ProjectCreate(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    project_type: str = Field(min_length=2, max_length=80)
    center: str = Field(default="غير محدد", max_length=100)
    village: str = Field(default="غير محدد", max_length=120)
    contractor: str = Field(default="", max_length=180)
    contractor_email: str = Field(default="", max_length=255)
    consultant: str = Field(default="", max_length=180)
    consultant_email: str = Field(default="", max_length=255)
    planned_percent: float = Field(default=0, ge=0, le=100)
    actual_percent: float = Field(default=0, ge=0, le=100)
    status: str = Field(default="جاري", max_length=40)
    target_date: str = Field(default="", max_length=10)
    notes: str = Field(default="", max_length=4000)

class ProjectUpdate(BaseModel):
    planned_percent: float | None = Field(default=None, ge=0, le=100)
    actual_percent: float | None = Field(default=None, ge=0, le=100)
    status: str | None = Field(default=None, max_length=40)
    target_date: str | None = Field(default=None, max_length=10)
    notes: str | None = Field(default=None, max_length=4000)

def visible_projects(db: DBSession, user: User):
    query = db.query(Project)
    if user.role == "contractor":
        query = query.filter(Project.contractor_email == user.email)
    elif user.role == "consultant":
        query = query.filter(Project.consultant_email == user.email)
    elif user.role not in STAFF_ROLES:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return query.order_by(Project.created_at.desc()).all()

def serialize(project: Project):
    return {key: getattr(project, key) for key in (
        "id","name","project_type","center","village","contractor","contractor_email",
        "consultant","consultant_email","planned_percent","actual_percent","status",
        "target_date","notes"
    )}

@router.get("/projects")
def list_projects(user: User = Depends(current_user), db: DBSession = Depends(get_db)):
    return [serialize(p) for p in visible_projects(db, user)]

@router.post("/projects", dependencies=[Depends(require_csrf)])
def create_project(data: ProjectCreate, user: User = Depends(current_user), db: DBSession = Depends(get_db)):
    if user.role not in STAFF_ROLES:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    project = Project(**data.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return serialize(project)

@router.patch("/projects/{project_id}", dependencies=[Depends(require_csrf)])
def update_project(project_id: int, data: ProjectUpdate, user: User = Depends(current_user), db: DBSession = Depends(get_db)):
    if user.role not in STAFF_ROLES:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(project, key, value)
    db.commit()
    db.refresh(project)
    return serialize(project)

@router.get("/dashboard")
def dashboard(user: User = Depends(current_user), db: DBSession = Depends(get_db)):
    projects = visible_projects(db, user)
    today = date.today().isoformat()
    delayed = [p for p in projects if p.target_date and p.target_date < today and p.actual_percent < 100 and p.status != "منتهي"]
    known_progress = [p.actual_percent for p in projects
                      if UNKNOWN_PROGRESS_MARKER not in (p.notes or "")]
    average = round(sum(known_progress) / len(known_progress), 1) if known_progress else None
    return {
        "total_projects": len(projects),
        "delayed_projects": len(delayed),
        "completed_projects": sum(1 for p in projects if p.actual_percent >= 100 or p.status == "منتهي"),
        "average_completion": average,
        "projects": [serialize(p) for p in projects[:8]],
    }
