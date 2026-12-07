# MusePilot Security Architecture

- **Authentication**: Argon2 / PBKDF2 password hashing, 30-min JWT access tokens, 7-day rotating refresh tokens with server-side `RefreshTokenSession` revocation, brute-force lockout (5 attempts -> 15 min lock), optional TOTP 2FA, and expiring email verification / password reset tokens.
- **Authorization & Tenant Isolation**: Every domain query and object mutation is scoped to `request.active_workspace` via `IsWorkspaceMember`, `IsWorkspaceWriteAllowed`, and `IsFinanceAuthorized` permission classes. Read-only analysts are blocked from mutations.
- **Field & File Security**: OAuth and MFA secrets are encrypted at rest using Fernet (`common/encryption.py`). Receipt uploads validate extension, MIME type, 10 MB size cap, magic-byte signatures, and randomize filenames (`common/file_security.py`).
- **AI Security**: Prompt-injection phrases attempting cross-workspace access are blocked; financial answers are computed deterministically from SQL queries, never hallucinated.
- **HTTP Headers**: `SecurityHeadersMiddleware` enforces `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy`, and `Content-Security-Policy`.
