"""Authentication service with business logic."""

from datetime import datetime, timedelta
from typing import Optional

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
from app.schemas.auth import Token, UserResponse


class AuthService:
    """Service for authentication operations."""

    def __init__(self, db: Session):
        """Initialize auth service."""
        self.db = db
        self.email_service = EmailService()

    async def register_user(self, email: str, password: str) -> dict[str, str]:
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
            "message": "Registration successful. Please check your email to verify your account.",  # noqa: E501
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
        expires_at = datetime.utcnow() + timedelta(
            days=settings.refresh_token_expiry_days
        )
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
                id_token_str, requests.Request(), settings.google_client_id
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
            expires_at = datetime.utcnow() + timedelta(
                days=settings.refresh_token_expiry_days
            )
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
        return {"message": "If the email exists, a password reset link has been sent."}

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
                RefreshToken.revoked == False,  # noqa: E712
            ).update({"revoked": True})

            self.db.commit()

        # Delete used token
        self.db.delete(reset_token)
        self.db.commit()

        return {
            "message": "Password reset successful. You can now log in with your new password."  # noqa: E501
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
                RefreshToken.revoked == False,  # noqa: E712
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
