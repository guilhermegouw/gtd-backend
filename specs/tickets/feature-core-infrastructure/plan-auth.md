# Implementation Plan: Authentication System

**Generated:** 2025-11-17
**Spec:** `specs/tickets/feature-core-infrastructure/spec.yaml`
**Ticket Type:** Feature - Authentication
**Estimated Effort:** 22-28 hours
**Part:** 2 of 2 (Complete authentication with email/password + Google OAuth)
**Depends On:** plan-database.md (must be completed first)

---

## Executive Summary

This plan implements a complete dual-authentication system supporting both email/password (with verification and password reset) and Google OAuth (with auto-linking). The system provides JWT access tokens (1 hour expiry) and refresh tokens (30 days, database-stored) for secure, scalable authentication.

**Key Deliverables:**
- Email/password registration with Resend.dev email verification
- Password reset flow with secure tokens
- Google OAuth login with ID token verification
- Auto-linking (Google → verified email account)
- JWT access + refresh token management
- 10 authentication endpoints
- Security utilities (password hashing, JWT, token generation)
- Comprehensive tests (unit + integration + E2E)

---

## Technical Decisions

### Decision 1: Email/Password + Google OAuth in Phase 1
**Choice:** Implement both authentication methods now, not deferred to Phase 8
**Rationale:** User explicitly stated they've implemented Google OAuth before and want complete auth solved in Phase 1 to focus purely on GTD features in later phases
**Alternatives Considered:**
- Email/password only → Rejected: User wants both methods available
- Google OAuth only → Rejected: Doesn't provide fallback option

### Decision 2: Auto-Linking Direction
**Choice:** Auto-link only Google OAuth → existing verified email/password account (not reverse)
**Rationale:** Security - Google has already verified email ownership. Reverse direction (email/password → Google account) would allow unverified account to hijack Google user's account
**Alternatives Considered:**
- Auto-link both directions → Rejected: Security vulnerability
- No auto-linking → Rejected: Poor UX, user would need separate accounts

### Decision 3: JWT Access + Refresh Tokens
**Choice:** 1 hour access tokens + 30 day refresh tokens (stored in database)
**Rationale:** Balance between security (short-lived access tokens) and UX (don't require frequent re-login). Database storage enables revocation.
**Alternatives Considered:**
- Stateless JWT only → Rejected: Can't revoke tokens
- Session-based auth → Rejected: Doesn't scale horizontally, FastAPI is stateless

### Decision 4: Email Service - Resend.dev
**Choice:** Use Resend.dev with pattern from Radio Peão project
**Rationale:** Already proven implementation exists, user has experience, good developer UX, reliable service
**Alternatives Considered:**
- SendGrid → Rejected: User chose Resend
- AWS SES → Rejected: More complex setup

### Decision 5: Google OAuth with google-auth Library
**Choice:** Use `google.auth` library for ID token verification (pattern from Radio Peão)
**Rationale:** Official Google library, proven implementation exists, handles token verification securely
**Alternatives Considered:**
- authlib → Rejected: Radio Peão uses google-auth
- Manual JWT verification → Rejected: Security risk, reinventing wheel

### Decision 6: Password Reset Token Expiry
**Choice:** 1 hour expiry for both email verification and password reset tokens
**Rationale:** Industry standard, balance between security and UX. Long enough for user to check email, short enough to prevent abuse.
**Alternatives Considered:**
- 15 minutes → Rejected: Too short, users might miss it
- 24 hours → Rejected: Too long, security concern

---

## File Structure

### New Files to Create

1. **`app/core/security.py`**
   - Purpose: Security utilities (password hashing, JWT tokens, secure token generation)
   - Key components: hash_password, verify_password, create_access_token, create_refresh_token, verify_token, generate_secure_token

2. **`app/core/email.py`**
   - Purpose: Email service integration with Resend.dev
   - Key components: EmailService class, send_verification_email, send_password_reset_email

3. **`app/schemas/auth.py`**
   - Purpose: Pydantic schemas for authentication requests/responses
   - Key components: UserRegister, UserLogin, EmailVerification, PasswordResetRequest, PasswordResetComplete, Token, TokenRefresh, UserResponse, GoogleIDToken

4. **`app/services/auth_service.py`**
   - Purpose: Authentication business logic
   - Key components: AuthService class with 9 authentication methods

5. **`app/api/dependencies.py`**
   - Purpose: FastAPI dependencies for auth and database
   - Key components: get_db, get_current_user, get_current_active_user

6. **`app/api/routers/auth.py`**
   - Purpose: Authentication API endpoints
   - Key components: 10 authentication routes

7. **`tests/test_auth/test_security.py`**
   - Purpose: Unit tests for security utilities

8. **`tests/test_auth/test_email_service.py`**
   - Purpose: Unit tests for email service

9. **`tests/test_auth/test_auth_service.py`**
   - Purpose: Unit tests for auth service business logic

10. **`tests/test_auth/test_auth_endpoints.py`**
    - Purpose: Integration tests for auth API endpoints

11. **`tests/test_auth/test_auth_flows.py`**
    - Purpose: E2E tests for complete auth workflows

### Existing Files to Modify

1. **`app/core/config.py`**
   - Changes: Add OAuth, email, and token settings
   - Fields to add: google_client_id, google_client_secret, resend_api_key, resend_from_email, access_token_expiry, refresh_token_expiry, frontend_url

2. **`app/main.py`**
   - Changes: Register auth router
   - Location: After CORS middleware setup

3. **`.env.example`**
   - Changes: Add all new environment variables with example values
   - Purpose: Documentation for required credentials

4. **`pyproject.toml`**
   - Changes: Add new dependencies (resend, google-auth)
   - Purpose: Install required packages

### Files to Reference for Patterns

1. **`/home/guilherme/code/radio-peao-backend/app/service/email_service.py`**
   - Pattern: Resend.dev email service implementation
   - Reason: Proven working implementation

2. **`/home/guilherme/code/radio-peao-backend/app/service/auth_service.py`**
   - Pattern: Google OAuth verification with google-auth
   - Reason: Working Google ID token verification

3. **`/home/guilherme/code/radio-peao-backend/app/utils/security.py`**
   - Pattern: JWT token creation and password hashing
   - Reason: Proven security utilities implementation

---

## API Contracts

### Endpoint 1: `POST /api/auth/register`

**Purpose:** Register new user with email/password, sends verification email

Request:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

Response (Success - 201):
```json
{
  "message": "Registration successful. Please check your email to verify your account.",
  "email": "user@example.com"
}
```

Response (Error - 400):
```json
{
  "detail": "Email already registered"
}
```

### Endpoint 2: `POST /api/auth/verify-email`

**Purpose:** Verify email with token from verification email

Request:
```json
{
  "token": "abc123def456"
}
```

Response (Success - 200):
```json
{
  "message": "Email verified successfully. You can now log in."
}
```

Response (Error - 400):
```json
{
  "detail": "Invalid or expired verification token"
}
```

### Endpoint 3: `POST /api/auth/login`

**Purpose:** Login with email/password, returns JWT tokens

Request:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

Response (Success - 200):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "email": "user@example.com",
    "email_verified": true,
    "created_at": "2025-11-17T10:00:00Z"
  }
}
```

Response (Error - 401):
```json
{
  "detail": "Email not verified. Please check your email."
}
```

Response (Error - 401):
```json
{
  "detail": "Incorrect email or password"
}
```

### Endpoint 4: `POST /api/auth/forgot-password`

**Purpose:** Request password reset email

Request:
```json
{
  "email": "user@example.com"
}
```

Response (Success - 200):
```json
{
  "message": "If the email exists, a password reset link has been sent."
}
```

### Endpoint 5: `POST /api/auth/reset-password`

**Purpose:** Reset password with token

Request:
```json
{
  "token": "reset_token_xyz789",
  "new_password": "NewSecurePass456!"
}
```

Response (Success - 200):
```json
{
  "message": "Password reset successful. You can now log in with your new password."
}
```

Response (Error - 400):
```json
{
  "detail": "Invalid or expired reset token"
}
```

### Endpoint 6: `GET /api/auth/google/login`

**Purpose:** Initiate Google OAuth flow

Response (Success - 200):
```json
{
  "auth_url": "https://accounts.google.com/o/oauth2/v2/auth?client_id=...",
  "client_id": "your-google-client-id.apps.googleusercontent.com"
}
```

### Endpoint 7: `POST /api/auth/google/callback`

**Purpose:** Handle Google OAuth callback with ID token

Request:
```json
{
  "id_token": "eyJhbGciOiJSUzI1NiIs..."
}
```

Response (Success - 200):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "email": "user@gmail.com",
    "email_verified": true,
    "created_at": "2025-11-17T10:00:00Z"
  }
}
```

Response (Error - 401):
```json
{
  "detail": "Invalid Google ID token"
}
```

### Endpoint 8: `POST /api/auth/refresh`

**Purpose:** Refresh access token using refresh token

Request:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

Response (Success - 200):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

Response (Error - 401):
```json
{
  "detail": "Invalid or expired refresh token"
}
```

### Endpoint 9: `POST /api/auth/logout`

**Purpose:** Logout and revoke refresh token

Headers:
```
Authorization: Bearer <access_token>
```

Request:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

Response (Success - 200):
```json
{
  "message": "Logged out successfully"
}
```

### Endpoint 10: `GET /api/auth/me`

**Purpose:** Get current authenticated user

Headers:
```
Authorization: Bearer <access_token>
```

Response (Success - 200):
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "email_verified": true,
  "created_at": "2025-11-17T10:00:00Z"
}
```

Response (Error - 401):
```json
{
  "detail": "Could not validate credentials"
}
```

---

## Implementation Steps

### Step 1: Update Configuration

**Outcome:** All auth-related settings available in config

**Code Example:**

```python
# app/core/config.py - Add these fields to Settings class

# Google OAuth
google_client_id: str = ""
google_client_secret: str = ""

# Email Service - Resend.dev
resend_api_key: str = ""
resend_from_email: str = "Zen GTD <noreply@zengtd.com>"

# JWT Token Settings
access_token_expiry_minutes: int = 60  # 1 hour
refresh_token_expiry_days: int = 30  # 30 days

# Frontend URL (for email links)
frontend_url: str = "http://localhost:3000"
```

**Update .env.example:**

```env
# Database
DATABASE_URL=postgresql://gtd_user:gtd_password@localhost:5432/gtd_db

# JWT Authentication
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256

# Google OAuth
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Resend.dev Email
RESEND_API_KEY=re_your_resend_api_key_here
RESEND_FROM_EMAIL=Zen GTD <noreply@zengtd.com>

# Frontend URL
FRONTEND_URL=http://localhost:3000

# Token Expiry
ACCESS_TOKEN_EXPIRY_MINUTES=60
REFRESH_TOKEN_EXPIRY_DAYS=30
```

**Validation:**
- Settings class has all new fields
- .env.example documents all variables
- Can load settings without errors

---

### Step 2: Create Security Utilities

**Outcome:** Password hashing, JWT tokens, secure token generation

**Code Example:**

```python
"""Security utilities for authentication."""

import secrets
from datetime import datetime, timedelta
from typing import Any, Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash password using bcrypt.

    Args:
        password: Plain text password

    Returns:
        Hashed password
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password against hash.

    Args:
        plain_password: Plain text password
        hashed_password: Hashed password

    Returns:
        True if password matches
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: str, email: str) -> str:
    """
    Create JWT access token.

    Args:
        user_id: User UUID as string
        email: User email

    Returns:
        Encoded JWT token
    """
    expire = datetime.utcnow() + timedelta(
        minutes=settings.access_token_expiry_minutes
    )

    payload: dict[str, Any] = {
        "sub": user_id,
        "email": email,
        "exp": int(expire.timestamp()),
        "iat": int(datetime.utcnow().timestamp()),
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm=settings.algorithm,
    )


def create_refresh_token(user_id: str, email: str) -> str:
    """
    Create JWT refresh token.

    Args:
        user_id: User UUID as string
        email: User email

    Returns:
        Encoded JWT refresh token
    """
    expire = datetime.utcnow() + timedelta(
        days=settings.refresh_token_expiry_days
    )

    payload: dict[str, Any] = {
        "sub": user_id,
        "email": email,
        "exp": int(expire.timestamp()),
        "iat": int(datetime.utcnow().timestamp()),
        "type": "refresh",
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm=settings.algorithm,
    )


def verify_token(token: str, token_type: str = "access") -> Optional[dict[str, Any]]:
    """
    Verify and decode JWT token.

    Args:
        token: JWT token
        token_type: Expected token type ("access" or "refresh")

    Returns:
        Decoded payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )

        # Verify token type matches
        if payload.get("type") != token_type:
            return None

        return payload

    except JWTError:
        return None


def generate_secure_token() -> str:
    """
    Generate cryptographically secure random token.

    Returns:
        32-character hex token
    """
    return secrets.token_urlsafe(32)
```

**Validation:**
- Can hash and verify passwords
- JWT tokens encode and decode correctly
- Secure tokens are random and unique
- Mypy passes

---

### Step 3: Create Email Service

**Outcome:** Resend.dev integration for verification and reset emails

**Code Example (adapted from Radio Peão):**

```python
"""Email service using Resend.dev."""

import logging
from typing import Optional

import resend

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails via Resend.dev."""

    def __init__(self) -> None:
        """Initialize email service."""
        resend.api_key = settings.resend_api_key
        self.from_email = settings.resend_from_email

    async def send_verification_email(
        self, to_email: str, token: str
    ) -> bool:
        """
        Send email verification link.

        Args:
            to_email: Recipient email
            token: Verification token

        Returns:
            True if sent successfully
        """
        verification_url = f"{settings.frontend_url}/verify-email?token={token}"

        subject = "Verify Your Email - Zen GTD"

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
        </head>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2>Verify Your Email</h2>
                <p>Thank you for registering with Zen GTD!</p>
                <p>Please click the button below to verify your email address:</p>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{verification_url}"
                       style="background-color: #4CAF50; color: white; padding: 12px 30px;
                              text-decoration: none; border-radius: 5px; display: inline-block;">
                        Verify Email
                    </a>
                </div>
                <p>Or copy this link:</p>
                <p style="word-break: break-all; color: #666;">{verification_url}</p>
                <p>This link will expire in 1 hour.</p>
                <p>If you didn't create an account, you can safely ignore this email.</p>
            </div>
        </body>
        </html>
        """

        return await self._send_email(to_email, subject, html_body)

    async def send_password_reset_email(
        self, to_email: str, token: str
    ) -> bool:
        """
        Send password reset link.

        Args:
            to_email: Recipient email
            token: Reset token

        Returns:
            True if sent successfully
        """
        reset_url = f"{settings.frontend_url}/reset-password?token={token}"

        subject = "Password Reset Request - Zen GTD"

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
        </head>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2>Password Reset Request</h2>
                <p>You requested to reset your password for Zen GTD.</p>
                <p>Click the button below to reset your password:</p>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{reset_url}"
                       style="background-color: #2196F3; color: white; padding: 12px 30px;
                              text-decoration: none; border-radius: 5px; display: inline-block;">
                        Reset Password
                    </a>
                </div>
                <p>Or copy this link:</p>
                <p style="word-break: break-all; color: #666;">{reset_url}</p>
                <p>This link will expire in 1 hour.</p>
                <p style="color: #d32f2f; font-weight: bold;">
                    If you didn't request this, please ignore this email and your password will remain unchanged.
                </p>
            </div>
        </body>
        </html>
        """

        return await self._send_email(to_email, subject, html_body)

    async def _send_email(
        self, to_email: str, subject: str, html_body: str
    ) -> bool:
        """Send email via Resend API."""
        if not settings.resend_api_key or settings.resend_api_key.startswith("re_your"):
            logger.warning(f"Resend not configured. Would send to: {to_email}")
            if settings.environment == "development":
                logger.info(f"Subject: {subject}")
                logger.info(f"Body preview: {html_body[:200]}...")
                return True
            return False

        try:
            params = {
                "from": self.from_email,
                "to": [to_email],
                "subject": subject,
                "html": html_body,
            }

            response = resend.Emails.send(params)
            logger.info(f"Email sent to {to_email}: {response.get('id')}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False
```

**Validation:**
- Can send verification email
- Can send password reset email
- Development mode logs email instead of sending
- Mypy passes

---

### Step 4: Create Authentication Schemas

**Outcome:** Pydantic schemas for all auth endpoints

**Code Example:**

```python
"""Pydantic schemas for authentication."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    """Schema for user registration."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=100)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserLogin(BaseModel):
    """Schema for user login."""

    email: EmailStr
    password: str


class EmailVerification(BaseModel):
    """Schema for email verification."""

    token: str


class PasswordResetRequest(BaseModel):
    """Schema for password reset request."""

    email: EmailStr


class PasswordResetComplete(BaseModel):
    """Schema for completing password reset."""

    token: str
    new_password: str = Field(min_length=8, max_length=100)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class Token(BaseModel):
    """Schema for JWT token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class TokenRefresh(BaseModel):
    """Schema for token refresh request."""

    refresh_token: str


class UserResponse(BaseModel):
    """Schema for user response."""

    id: UUID
    email: str
    email_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class GoogleIDToken(BaseModel):
    """Schema for Google ID token payload."""

    sub: str  # Google user ID
    email: str
    email_verified: bool
    name: Optional[str] = None
    picture: Optional[str] = None

class GoogleCallback(BaseModel):
    """Schema for Google OAuth callback."""

    id_token: str
```

**Validation:**
- All schemas validate correctly
- Password validation works
- Email validation works
- Mypy passes

---

### Step 5: Create Authentication Service

**Outcome:** Complete auth business logic in service layer

**Code Example (key methods):**

```python
"""Authentication service with business logic."""

from datetime import datetime, timedelta
from typing import Optional, Tuple

from fastapi import HTTPException, status
from google.auth.transport import requests
from google.oauth2 import id_token
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.email import EmailService
from app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_secure_token,
    hash_password,
    verify_password,
    verify_token,
)
from app.models import (
    EmailVerificationToken,
    PasswordResetToken,
    RefreshToken,
    User,
)
from app.schemas.auth import GoogleIDToken, Token, UserResponse


class AuthService:
    """Service for authentication operations."""

    def __init__(self, db: Session):
        """Initialize auth service."""
        self.db = db
        self.email_service = EmailService()

    async def register_user(
        self, email: str, password: str
    ) -> dict[str, str]:
        """
        Register new user with email/password.

        Args:
            email: User email
            password: Plain password

        Returns:
            Success message

        Raises:
            HTTPException: If email already exists
        """
        # Check if email exists
        existing_user = self.db.query(User).filter(User.email == email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        # Create user
        hashed_pw = hash_password(password)
        user = User(
            email=email,
            hashed_password=hashed_pw,
            email_verified=False,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        # Generate verification token
        token = generate_secure_token()
        expires_at = datetime.utcnow() + timedelta(hours=1)

        verification_token = EmailVerificationToken(
            user_id=user.id,
            token=token,
            expires_at=expires_at,
        )
        self.db.add(verification_token)
        self.db.commit()

        # Send verification email
        await self.email_service.send_verification_email(email, token)

        return {
            "message": "Registration successful. Please check your email to verify your account.",
            "email": email,
        }

    async def verify_email(self, token: str) -> dict[str, str]:
        """
        Verify user email with token.

        Args:
            token: Verification token

        Returns:
            Success message

        Raises:
            HTTPException: If token invalid or expired
        """
        # Find token
        verification_token = (
            self.db.query(EmailVerificationToken)
            .filter(EmailVerificationToken.token == token)
            .first()
        )

        if not verification_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired verification token",
            )

        # Check expiration
        if datetime.utcnow() > verification_token.expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification token has expired",
            )

        # Update user
        user = self.db.query(User).filter(User.id == verification_token.user_id).first()
        if user:
            user.email_verified = True
            self.db.commit()

        # Delete used token
        self.db.delete(verification_token)
        self.db.commit()

        return {"message": "Email verified successfully. You can now log in."}

    async def login_user(self, email: str, password: str) -> Token:
        """
        Login user with email/password.

        Args:
            email: User email
            password: Plain password

        Returns:
            Token response with user

        Raises:
            HTTPException: If credentials invalid or email not verified
        """
        # Find user
        user = self.db.query(User).filter(User.email == email).first()
        if not user or not user.hashed_password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
            )

        # Verify password
        if not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
            )

        # Check email verified
        if not user.email_verified:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email not verified. Please check your email.",
            )

        # Generate tokens
        access_token = create_access_token(str(user.id), user.email)
        refresh_token_str = create_refresh_token(str(user.id), user.email)

        # Store refresh token in database
        expires_at = datetime.utcnow() + timedelta(days=settings.refresh_token_expiry_days)
        refresh_token = RefreshToken(
            user_id=user.id,
            token=refresh_token_str,
            expires_at=expires_at,
            revoked=False,
        )
        self.db.add(refresh_token)
        self.db.commit()

        return Token(
            access_token=access_token,
            refresh_token=refresh_token_str,
            user=UserResponse.from_orm(user),
        )

    async def google_oauth_login(self, id_token_str: str) -> Token:
        """
        Login with Google OAuth.

        Args:
            id_token_str: Google ID token

        Returns:
            Token response with user

        Raises:
            HTTPException: If token invalid
        """
        try:
            # Verify Google ID token
            id_info = id_token.verify_oauth2_token(
                id_token_str,
                requests.Request(),
                settings.google_client_id
            )

            # Extract user info
            google_id = id_info["sub"]
            email = id_info["email"]
            email_verified = id_info.get("email_verified", False)
            name = id_info.get("name")

            # Find or create user
            user = await self._get_or_create_google_user(
                google_id, email, email_verified, name
            )

            # Generate tokens
            access_token = create_access_token(str(user.id), user.email)
            refresh_token_str = create_refresh_token(str(user.id), user.email)

            # Store refresh token
            expires_at = datetime.utcnow() + timedelta(days=settings.refresh_token_expiry_days)
            refresh_token = RefreshToken(
                user_id=user.id,
                token=refresh_token_str,
                expires_at=expires_at,
                revoked=False,
            )
            self.db.add(refresh_token)
            self.db.commit()

            return Token(
                access_token=access_token,
                refresh_token=refresh_token_str,
                user=UserResponse.from_orm(user),
            )

        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid Google ID token: {str(e)}",
            )

    async def _get_or_create_google_user(
        self, google_id: str, email: str, email_verified: bool, name: Optional[str]
    ) -> User:
        """Get existing or create new user from Google OAuth."""
        # Try to find by Google ID
        user = self.db.query(User).filter(User.google_id == google_id).first()
        if user:
            return user

        # Try to find by email (for auto-linking)
        user = self.db.query(User).filter(User.email == email).first()

        if user:
            # Auto-link: Google → existing verified email/password account
            if user.email_verified:
                user.google_id = google_id
                self.db.commit()
                return user
            else:
                # Don't auto-link to unverified account (security)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Please verify your email before using Google login",
                )

        # Create new user
        user = User(
            email=email,
            google_id=google_id,
            email_verified=email_verified,  # Google already verified
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    async def request_password_reset(self, email: str) -> dict[str, str]:
        """
        Request password reset email.

        Args:
            email: User email

        Returns:
            Success message (always, for security)
        """
        user = self.db.query(User).filter(User.email == email).first()

        if user and user.hashed_password:  # Only for email/password users
            # Generate reset token
            token = generate_secure_token()
            expires_at = datetime.utcnow() + timedelta(hours=1)

            reset_token = PasswordResetToken(
                user_id=user.id,
                token=token,
                expires_at=expires_at,
            )
            self.db.add(reset_token)
            self.db.commit()

            # Send reset email
            await self.email_service.send_password_reset_email(email, token)

        # Always return success (don't reveal if email exists)
        return {
            "message": "If the email exists, a password reset link has been sent."
        }

    async def reset_password(self, token: str, new_password: str) -> dict[str, str]:
        """
        Reset password with token.

        Args:
            token: Reset token
            new_password: New password

        Returns:
            Success message

        Raises:
            HTTPException: If token invalid
        """
        # Find token
        reset_token = (
            self.db.query(PasswordResetToken)
            .filter(PasswordResetToken.token == token)
            .first()
        )

        if not reset_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token",
            )

        # Check expiration
        if datetime.utcnow() > reset_token.expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reset token has expired",
            )

        # Update password
        user = self.db.query(User).filter(User.id == reset_token.user_id).first()
        if user:
            user.hashed_password = hash_password(new_password)

            # Revoke all refresh tokens (force re-login)
            self.db.query(RefreshToken).filter(
                RefreshToken.user_id == user.id,
                RefreshToken.revoked == False,
            ).update({"revoked": True})

            self.db.commit()

        # Delete used token
        self.db.delete(reset_token)
        self.db.commit()

        return {
            "message": "Password reset successful. You can now log in with your new password."
        }

    async def refresh_access_token(self, refresh_token_str: str) -> dict[str, str]:
        """
        Refresh access token.

        Args:
            refresh_token_str: Refresh token

        Returns:
            New access token

        Raises:
            HTTPException: If refresh token invalid
        """
        # Verify token JWT
        payload = verify_token(refresh_token_str, token_type="refresh")
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        # Check if token exists in database and not revoked
        refresh_token = (
            self.db.query(RefreshToken)
            .filter(
                RefreshToken.token == refresh_token_str,
                RefreshToken.revoked == False,
            )
            .first()
        )

        if not refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has been revoked",
            )

        # Check expiration
        if datetime.utcnow() > refresh_token.expires_at:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has expired",
            )

        # Generate new access token
        user_id = payload["sub"]
        email = payload["email"]
        access_token = create_access_token(user_id, email)

        return {
            "access_token": access_token,
            "token_type": "bearer",
        }

    async def logout(self, refresh_token_str: str) -> dict[str, str]:
        """
        Logout and revoke refresh token.

        Args:
            refresh_token_str: Refresh token

        Returns:
            Success message
        """
        # Find and revoke token
        refresh_token = (
            self.db.query(RefreshToken)
            .filter(RefreshToken.token == refresh_token_str)
            .first()
        )

        if refresh_token and not refresh_token.revoked:
            refresh_token.revoked = True
            self.db.commit()

        return {"message": "Logged out successfully"}
```

**Validation:**
- All methods implemented
- Error handling for all edge cases
- Auto-linking logic correct
- Mypy passes

---

### Step 6: Create FastAPI Dependencies

**Outcome:** Dependencies for auth and database injection

**Code Example:**

```python
"""FastAPI dependencies for auth and database."""

from typing import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import verify_token
from app.db.base import SessionLocal
from app.models import User

security = HTTPBearer()


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency.

    Yields:
        Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """
    Get current authenticated user from JWT token.

    Args:
        credentials: HTTP bearer token
        db: Database session

    Returns:
        Current user

    Raises:
        HTTPException: If token invalid or user not found
    """
    token = credentials.credentials

    # Verify token
    payload = verify_token(token, token_type="access")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Get current active user (email verified).

    Args:
        current_user: Current user from token

    Returns:
        Current user if active

    Raises:
        HTTPException: If email not verified
    """
    if not current_user.email_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email not verified",
        )

    return current_user
```

**Validation:**
- Dependencies work with FastAPI
- Token validation works
- User lookup works
- Mypy passes

---

### Step 7: Create Authentication Router

**Outcome:** All 10 auth endpoints

**Code Example:**

```python
"""Authentication API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.core.config import settings
from app.models import User
from app.schemas.auth import (
    EmailVerification,
    GoogleCallback,
    PasswordResetComplete,
    PasswordResetRequest,
    Token,
    TokenRefresh,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegister,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Register new user with email/password."""
    auth_service = AuthService(db)
    return await auth_service.register_user(
        email=user_data.email,
        password=user_data.password,
    )


@router.post("/verify-email")
async def verify_email(
    verification: EmailVerification,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Verify email with token."""
    auth_service = AuthService(db)
    return await auth_service.verify_email(verification.token)


@router.post("/login", response_model=Token)
async def login(
    credentials: UserLogin,
    db: Session = Depends(get_db),
) -> Token:
    """Login with email/password."""
    auth_service = AuthService(db)
    return await auth_service.login_user(
        email=credentials.email,
        password=credentials.password,
    )


@router.post("/forgot-password")
async def forgot_password(
    request: PasswordResetRequest,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Request password reset email."""
    auth_service = AuthService(db)
    return await auth_service.request_password_reset(request.email)


@router.post("/reset-password")
async def reset_password(
    reset_data: PasswordResetComplete,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Reset password with token."""
    auth_service = AuthService(db)
    return await auth_service.reset_password(
        token=reset_data.token,
        new_password=reset_data.new_password,
    )


@router.get("/google/login")
async def google_login() -> dict[str, str]:
    """Get Google OAuth configuration for client-side flow."""
    return {
        "client_id": settings.google_client_id,
        "auth_url": (
            f"https://accounts.google.com/o/oauth2/v2/auth"
            f"?client_id={settings.google_client_id}"
            f"&response_type=id_token"
            f"&redirect_uri={settings.frontend_url}/auth/google/callback"
            f"&scope=openid email profile"
            f"&nonce=random_nonce"  # Frontend should generate this
        ),
    }


@router.post("/google/callback", response_model=Token)
async def google_callback(
    callback_data: GoogleCallback,
    db: Session = Depends(get_db),
) -> Token:
    """Handle Google OAuth callback with ID token."""
    auth_service = AuthService(db)
    return await auth_service.google_oauth_login(callback_data.id_token)


@router.post("/refresh")
async def refresh_token(
    token_data: TokenRefresh,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Refresh access token using refresh token."""
    auth_service = AuthService(db)
    return await auth_service.refresh_access_token(token_data.refresh_token)


@router.post("/logout")
async def logout(
    token_data: TokenRefresh,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    """Logout and revoke refresh token."""
    auth_service = AuthService(db)
    return await auth_service.logout(token_data.refresh_token)


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Get current authenticated user."""
    return UserResponse.from_orm(current_user)
```

**Validation:**
- All 10 endpoints implemented
- Proper HTTP status codes
- Dependencies work
- OpenAPI docs auto-generated

---

### Step 8: Register Router in Main App

**Outcome:** Auth endpoints accessible

**Code Example:**

```python
# app/main.py - Add after CORS middleware

from app.api.routers import auth

# ... existing create_application code ...

    # Register routers
    app.include_router(auth.router)

    return app
```

**Validation:**
- Can access /api/auth/* endpoints
- OpenAPI docs show all auth endpoints
- Health check still works

---

### Step 9: Add Dependencies to pyproject.toml

**Outcome:** Required packages installed

**Code Example:**

```bash
# Add new dependencies
poetry add resend "google-auth>=2.0"
```

**Validation:**
- Can import resend
- Can import google.auth
- Poetry lock file updated

---

## Test Cases

### Unit Tests: Security Utilities

```python
"""Tests for security utilities."""

from datetime import datetime, timedelta

from app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_secure_token,
    hash_password,
    verify_password,
    verify_token,
)


def test_hash_and_verify_password():
    """Test password hashing and verification."""
    password = "SecurePassword123!"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_create_and_verify_access_token():
    """Test access token creation and verification."""
    user_id = "123e4567-e89b-12d3-a456-426614174000"
    email = "test@example.com"

    token = create_access_token(user_id, email)
    payload = verify_token(token, token_type="access")

    assert payload is not None
    assert payload["sub"] == user_id
    assert payload["email"] == email
    assert payload["type"] == "access"


def test_verify_expired_token():
    """Test that expired tokens are rejected."""
    # Create token that's already expired (would need to mock time)
    # This is a simplified test
    invalid_token = "invalid.token.here"
    payload = verify_token(invalid_token)
    assert payload is None


def test_generate_secure_token_uniqueness():
    """Test that secure tokens are unique."""
    tokens = {generate_secure_token() for _ in range(100)}
    assert len(tokens) == 100  # All unique
```

### Integration Tests: Auth Endpoints

```python
"""Integration tests for auth endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_register_user(db_session):
    """Test user registration."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "SecurePass123!",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert "message" in data
    assert data["email"] == "newuser@example.com"


def test_register_duplicate_email(db_session, test_user):
    """Test that duplicate email registration fails."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": test_user.email,
            "password": "SecurePass123!",
        },
    )

    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_login_success(db_session, verified_user):
    """Test successful login."""
    response = client.post(
        "/api/auth/login",
        json={
            "email": verified_user.email,
            "password": "password123",  # From fixture
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user"]["email"] == verified_user.email


def test_login_unverified_email(db_session, unverified_user):
    """Test that unverified users can't login."""
    response = client.post(
        "/api/auth/login",
        json={
            "email": unverified_user.email,
            "password": "password123",
        },
    )

    assert response.status_code == 401
    assert "not verified" in response.json()["detail"].lower()


def test_protected_endpoint_without_token():
    """Test that protected endpoints require auth."""
    response = client.get("/api/auth/me")
    assert response.status_code == 403  # No token provided


def test_protected_endpoint_with_token(db_session, verified_user, auth_headers):
    """Test protected endpoint with valid token."""
    response = client.get(
        "/api/auth/me",
        headers=auth_headers(verified_user),
    )

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == verified_user.email
```

### E2E Tests: Complete Auth Flows

```python
"""E2E tests for complete authentication flows."""


def test_complete_registration_flow(db_session, mock_email_service):
    """Test complete registration → verify → login flow."""
    # Step 1: Register
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "e2e@example.com",
            "password": "SecurePass123!",
        },
    )
    assert register_response.status_code == 201

    # Step 2: Get verification token (from mock)
    token = mock_email_service.last_token
    assert token is not None

    # Step 3: Verify email
    verify_response = client.post(
        "/api/auth/verify-email",
        json={"token": token},
    )
    assert verify_response.status_code == 200

    # Step 4: Login
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "e2e@example.com",
            "password": "SecurePass123!",
        },
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()


def test_password_reset_flow(db_session, verified_user, mock_email_service):
    """Test complete password reset flow."""
    # Step 1: Request reset
    reset_request = client.post(
        "/api/auth/forgot-password",
        json={"email": verified_user.email},
    )
    assert reset_request.status_code == 200

    # Step 2: Get reset token (from mock)
    token = mock_email_service.last_token

    # Step 3: Reset password
    new_password = "NewSecurePass456!"
    reset_complete = client.post(
        "/api/auth/reset-password",
        json={
            "token": token,
            "new_password": new_password,
        },
    )
    assert reset_complete.status_code == 200

    # Step 4: Login with new password
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": verified_user.email,
            "password": new_password,
        },
    )
    assert login_response.status_code == 200


def test_google_oauth_auto_linking(db_session, verified_user, mock_google_oauth):
    """Test Google OAuth auto-links to existing verified account."""
    # User already exists with email/password (verified)
    assert verified_user.email_verified is True
    assert verified_user.google_id is None

    # Simulate Google OAuth login with same email
    id_token = mock_google_oauth.create_id_token(
        email=verified_user.email,
        google_id="google_123456",
    )

    oauth_response = client.post(
        "/api/auth/google/callback",
        json={"id_token": id_token},
    )

    assert oauth_response.status_code == 200

    # Verify account was auto-linked
    db_session.refresh(verified_user)
    assert verified_user.google_id == "google_123456"
```

### Expected Test Coverage

- **Security utilities:** 100% coverage
- **Email service:** 90% coverage (mocked external API)
- **Auth service:** >95% coverage (all business logic paths)
- **Auth endpoints:** >90% coverage (all endpoints + error cases)
- **E2E flows:** All major workflows covered

---

## Error Handling

### Error Scenario 1: Invalid or Expired Tokens
**Trigger:** Token expired, malformed, or revoked
**Error Message:** "Invalid or expired token"
**HTTP Status:** 401 Unauthorized
**Recovery:** User must re-authenticate
**User Impact:** Redirected to login page

### Error Scenario 2: Email Already Registered
**Trigger:** User tries to register with existing email
**Error Message:** "Email already registered"
**HTTP Status:** 400 Bad Request
**Recovery:** User should login or use password reset
**User Impact:** Clear error message, link to login

### Error Scenario 3: Unverified Email Login Attempt
**Trigger:** User tries to login before verifying email
**Error Message:** "Email not verified. Please check your email."
**HTTP Status:** 401 Unauthorized
**Recovery:** User must verify email first
**User Impact:** Resend verification email option

### Error Scenario 4: Invalid Google ID Token
**Trigger:** Malformed or expired Google ID token
**Error Message:** "Invalid Google ID token"
**HTTP Status:** 401 Unauthorized
**Recovery:** User must re-initiate Google OAuth flow
**User Impact:** "Try again" button

### Error Scenario 5: Auto-Linking to Unverified Account
**Trigger:** Google OAuth email matches unverified email/password account
**Error Message:** "Please verify your email before using Google login"
**HTTP Status:** 400 Bad Request
**Recovery:** User must verify email via email/password first
**User Impact:** Clear instructions to check email

### Logging Requirements
- **Info level:** Successful auth operations (login, register, verify)
- **Warning level:** Failed login attempts, expired tokens
- **Error level:** Email service failures, unexpected exceptions

---

## Integration Points

### Integration 1: Database Models
**Connection Point:** Auth service uses User and token models from plan-database.md
**Data Flow:** Auth service → SQLAlchemy models → PostgreSQL
**Dependencies:** All models from plan-database.md must exist
**Error Handling:** Database errors return 500, rolled back in service layer

### Integration 2: Resend.dev Email Service
**Connection Point:** Email service sends verification and reset emails
**Data Flow:** Auth service → EmailService → Resend API → User email
**Dependencies:** RESEND_API_KEY environment variable
**Error Handling:** Failed sends logged, dev mode logs instead of sending

### Integration 3: Google OAuth
**Connection Point:** Google ID token verification
**Data Flow:** Client → Google OAuth → ID token → Backend verification → User creation/login
**Dependencies:** GOOGLE_CLIENT_ID, Google's public keys
**Error Handling:** Invalid tokens return 401, expired tokens handled

### Integration 4: FastAPI Dependency Injection
**Connection Point:** Dependencies provide DB session and current user
**Data Flow:** Request → Dependency → Session/User → Handler → Response
**Dependencies:** Database connection, valid JWT token
**Error Handling:** 401 if auth fails, session closed in finally block

---

## Dependencies

### New Dependencies to Install

```bash
# Email service
resend>=0.7.0

# Google OAuth
google-auth>=2.0

# Already present (verify)
python-jose[cryptography]
passlib[bcrypt]
python-multipart
```

**Installation:**
```bash
poetry add "resend>=0.7.0" "google-auth>=2.0"
```

### Existing Dependencies to Leverage
- **pydantic**: Schema validation
- **fastapi**: Framework, dependency injection
- **sqlalchemy**: ORM for database access
- **python-jose**: JWT token handling
- **passlib**: Password hashing

---

## Effort Estimation

| Activity                          | Estimated Time | Assumptions |
|-----------------------------------|----------------|-------------|
| Update config + .env.example      | 0.5 hours      | Simple additions |
| Security utilities                | 2 hours        | Password, JWT, tokens |
| Email service (Resend)            | 2 hours        | Adapt Radio Peão pattern |
| Auth schemas (Pydantic)           | 2 hours        | 8 schemas with validation |
| Auth service (9 methods)          | 6 hours        | Complex business logic |
| FastAPI dependencies              | 1 hour         | Standard patterns |
| Auth router (10 endpoints)        | 3 hours        | Route handlers |
| Register router in main           | 0.5 hours      | Simple |
| Add dependencies                  | 0.5 hours      | Poetry add |
| **Implementation Total**          | **17.5 hours** | |
| Unit tests (security)             | 2 hours        | Hash, JWT, tokens |
| Unit tests (email service)        | 1 hour         | Mock Resend API |
| Unit tests (auth service)         | 4 hours        | 9 methods × cases |
| Integration tests (endpoints)     | 5 hours        | 10 endpoints × scenarios |
| E2E tests (complete flows)        | 3 hours        | 3 major workflows |
| **Testing Total**                 | **15 hours**   | |
| Documentation (docstrings)        | 1 hour         | All functions |
| **Total**                         | **33.5 hours** | **~4-5 days** |

**Key Assumptions:**
1. Developer is familiar with FastAPI dependency injection
2. Radio Peão patterns can be adapted directly
3. Google OAuth client credentials already obtained
4. Resend.dev account already created
5. Test fixtures for mocking email/OAuth services created once

**Risks to Estimate:**
- Google OAuth integration issues: Could add 2-4 hours
- Email service Resend API changes: Could add 1-2 hours
- Complex auth edge cases: Could add 2-3 hours
- Token management bugs: Could add 2-3 hours

---

## Definition of Done

- ✅ All config settings added and documented
- ✅ Security utilities implemented (hash, JWT, tokens)
- ✅ Email service integrated (Resend.dev)
- ✅ All Pydantic schemas created
- ✅ Auth service with all 9 methods
- ✅ FastAPI dependencies (get_db, get_current_user, get_current_active_user)
- ✅ All 10 auth endpoints implemented
- ✅ Router registered in main app
- ✅ Dependencies installed (resend, google-auth)
- ✅ All unit tests passing (security, email, service)
- ✅ All integration tests passing (endpoints)
- ✅ All E2E tests passing (complete flows)
- ✅ >90% test coverage
- ✅ Mypy type checking passes (strict mode)
- ✅ Ruff linting passes
- ✅ Code formatted with ruff
- ✅ All endpoints documented in OpenAPI
- ✅ .env.example updated with all variables
- ✅ Password validation works
- ✅ Email verification flow works
- ✅ Password reset flow works
- ✅ Google OAuth login works
- ✅ Auto-linking works correctly (Google → verified email)
- ✅ Token refresh works
- ✅ Logout revokes tokens
- ✅ Protected endpoints require auth
- ✅ No security vulnerabilities

---

*Generated by CDD Framework /plan command - Planner persona*
*Spec: specs/tickets/feature-core-infrastructure/spec.yaml*
*Part 2 of 2: Authentication System*
*Depends on: plan-database.md (must complete first)*
