from app.permissions import has_permission
def test_head_has_all_permissions():
 assert has_permission("head","users:manage")
def test_roles_are_restricted():
 assert has_permission("contractor","own_projects:update")
 assert not has_permission("contractor","projects:approve")
 assert not has_permission("engineer","users:manage")
