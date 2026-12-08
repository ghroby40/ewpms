from fastapi import Depends,HTTPException
from .deps import current_user
ROLE_PERMISSIONS={
 "head":{"*"},
 "department_manager":{"projects:read","projects:update","projects:approve","followups:read","followups:update","reports:read","decisions:read"},
 "engineer":{"projects:read","followups:read","followups:create","followups:update"},
 "contractor":{"own_projects:read","own_projects:update","own_followups:create"},
 "consultant":{"assigned_projects:read","technical_observations:create","technical_observations:update"},
}
def has_permission(role:str,permission:str)->bool:
 grants=ROLE_PERMISSIONS.get(role,set())
 return "*" in grants or permission in grants
def require_permission(permission:str):
 def checker(user=Depends(current_user)):
  if not has_permission(user.role,permission): raise HTTPException(status_code=403,detail="Permission denied")
  return user
 return checker
