# Rate limiting is intentionally not implemented in-process: use a shared
# Redis-backed limiter at the API edge before exposing login publicly.
