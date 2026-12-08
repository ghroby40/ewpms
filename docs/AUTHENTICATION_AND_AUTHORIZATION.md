# EWPMS Authentication & Authorization

## Scope and status
Initial authentication foundation on branch `security/auth-foundation`. This is a working scaffold, not a production security certification. Domain modules and resource ownership checks still need implementation.

## Components
- FastAPI authentication endpoints under `/api/auth`.
- SQLAlchemy tables: users, authentication sessions, audit events.
- Argon2 password hashing via pwdlib.
- HS256 JWT access token in an HttpOnly cookie.
- Random opaque refresh token in an HttpOnly cookie; only its SHA-256 digest is stored in the database.
- CSRF cookie + matching `X-CSRF-Token` header; state-changing session endpoints validate trusted Origin and the server-side CSRF digest.
- React client sends cookies with `credentials: include`.

## Authentication flow
1. `POST /api/auth/login`: verify email/password and active status; create server-side session and issue cookies.
2. Protected endpoint: validate JWT signature, algorithm and expiry; resolve its session ID; reject revoked sessions or inactive users.
3. `POST /api/auth/refresh`: validate CSRF and refresh-token digest; rotate refresh and CSRF secrets; issue a new short-lived access token.
4. `POST /api/auth/logout`: revoke the matching server-side session and clear cookies.
5. `POST /api/auth/change-password`: verify current password, update Argon2 hash and revoke all sessions.

## Credential lifecycle
- Passwords: Argon2 hashes only; plaintext is never persisted.
- Access token: 15-minute default.
- Refresh token: 7-day default; opaque random token; database stores SHA-256 digest only.
- CSRF: random secret; digest stored in session row.
- Signing key: required environment variable; startup rejects short/default keys.
- Database credentials: environment-injected; PostgreSQL has no published host port in the revised Compose file.

## Role model
Role identifiers map to the business roles in the project README:
| Role key | Business role | Initial grants |
|---|---|---|
| head | رئيس الجهاز | all permissions |
| department_manager | مدير إدارة | read/update/approve project and follow-up operations |
| engineer | مهندس متابعة | project read and follow-up entry/update |
| contractor | شركة منفذة | own-project read/update and own follow-up creation |
| consultant | استشاري | assigned-project read and technical observations |

The centralized matrix is in `backend/app/permissions.py`. Use `require_permission("domain:action")` on every business endpoint. This matrix is only a baseline: contractor/consultant permissions must additionally enforce row-level project assignment/ownership in the database. Never rely on a client-supplied role or object ID alone.

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| POST | /api/auth/login | Authenticate and create session |
| POST | /api/auth/refresh | Rotate refresh token |
| POST | /api/auth/logout | Revoke current session |
| GET | /api/auth/me | Return current user |
| POST | /api/auth/change-password | Change password and revoke sessions |
| GET | /health | Liveness |
| GET | /api/dashboard | Authenticated smoke endpoint |

## Required production work
- Add Alembic migrations; current scaffold uses `create_all` at startup.
- Add rate limiting, login throttling and abuse monitoring.
- Make refresh rotation atomic and add reuse detection / family revocation.
- Add session inventory/revocation and MFA for privileged roles.
- Add user provisioning, invitation, password recovery and admin account management.
- Add resource-level authorization and tenant/assignment boundaries to all project, contractor and consultant endpoints.
- Add integration tests against PostgreSQL for cookie flags, CSRF, rotation, logout, inactive accounts, authorization and concurrency.
- Deploy only behind HTTPS/reverse proxy with secure cookies, strict CORS, host validation, secret manager and backups.

## Configuration
Copy `.env.example` to `.env`; replace every placeholder. For local HTTP only, set `COOKIE_SECURE=false`. Production must use `COOKIE_SECURE=true` and exact HTTPS origins. Remove bootstrap credentials after initial administrator creation.
