# EWPMS Authentication & Authorization

## Scope and status
Initial authentication and user-administration foundation on branch `security/auth-foundation`. This is not a production security certification. Domain modules and row-level access checks remain to be implemented.

## Components
- FastAPI authentication endpoints under `/api/auth` and user administration under `/api/users`.
- SQLAlchemy tables: users, authentication sessions, audit events.
- Argon2 password hashing via pwdlib.
- HS256 JWT access token in an HttpOnly cookie (15-minute default).
- Random opaque refresh token in an HttpOnly cookie (7-day default); only its SHA-256 digest is stored.
- CSRF cookie + matching `X-CSRF-Token` header; state-changing session and user-management endpoints validate trusted Origin and server-side CSRF digest.
- React client sends cookies with `credentials: include`; Vite proxies `/api` to the backend service in Compose.

## Authentication flow
1. `POST /api/auth/login`: verify email/password and active status; create server-side session and issue cookies.
2. Protected endpoint: validate JWT signature, algorithm and expiry; resolve its session ID; reject revoked, expired sessions or inactive users.
3. `POST /api/auth/refresh`: validate CSRF and refresh-token digest; rotate refresh and CSRF secrets; issue a new short-lived access token.
4. `POST /api/auth/logout`: revoke the matching server-side session and clear cookies.
5. `POST /api/auth/change-password`: verify current password, update Argon2 hash and revoke all sessions.

## User administration
All endpoints require an authenticated `head` role:
- `GET /api/users`: list users (safe fields only).
- `POST /api/users`: create a user with a temporary/initial password of at least 12 characters.
- `PATCH /api/users/{id}`: update name, role or active state.
- Role changes and deactivation revoke that user's active sessions.
- The system prevents deactivation/demotion of the last active head account and prevents an administrator from deactivating their own account.
- Mutating operations require CSRF validation and write audit events.

## Role model
| Role key | Business role | Initial grants |
|---|---|---|
| head | رئيس الجهاز | all permissions; user administration |
| department_manager | مدير إدارة | read/update/approve project and follow-up operations |
| engineer | مهندس متابعة | project read and follow-up entry/update |
| contractor | شركة منفذة | own-project read/update and own follow-up creation |
| consultant | استشاري | assigned-project read and technical observations |

The initial permission matrix is in `backend/app/permissions.py`. Apply `require_permission("domain:action")` on each business endpoint. Contractor and consultant access must additionally enforce project ownership/assignment in the database.

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| POST | /api/auth/login | Authenticate and create session |
| POST | /api/auth/refresh | Rotate refresh token |
| POST | /api/auth/logout | Revoke current session |
| GET | /api/auth/me | Current user |
| POST | /api/auth/change-password | Change password and revoke sessions |
| GET | /api/users | List users (head only) |
| POST | /api/users | Create user (head only) |
| PATCH | /api/users/{id} | Update user (head only) |
| GET | /health | Liveness |

## Required production work
- Add Alembic migrations; current scaffold uses `create_all` at startup.
- Add shared Redis-backed rate limiting and login abuse monitoring.
- Add refresh-token family/reuse detection and concurrent-rotation integration tests.
- Add session inventory/revocation, MFA for privileged roles, password recovery and invitation/provisioning workflows.
- Add resource-level authorization and tenant/assignment boundaries to all project, contractor and consultant endpoints.
- Add PostgreSQL integration tests for cookie flags, CSRF, rotation, logout, inactive accounts and authorization.
- Deploy only behind HTTPS/reverse proxy with strict CORS, host validation, secret manager and backups.

## Configuration
Copy `.env.example` to `.env`; replace every placeholder. For local HTTP only, set `COOKIE_SECURE=false`. Production must use `COOKIE_SECURE=true` and exact HTTPS origins. Remove bootstrap credentials after initial administrator creation.
