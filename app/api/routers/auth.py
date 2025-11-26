"""Authentication API endpoints."""

from fastapi import APIRouter, Depends, status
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
