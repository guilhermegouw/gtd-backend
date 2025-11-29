"""Email service using Resend.dev."""

import logging

import resend

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails via Resend.dev."""

    def __init__(self) -> None:
        """Initialize email service."""
        resend.api_key = settings.resend_api_key
        self.from_email = settings.resend_from_email

    async def send_verification_email(self, to_email: str, token: str) -> bool:
        """
        Send email verification link.

        Args:
            to_email: Recipient email
            token: Verification token

        Returns:
            True if sent successfully
        """
        verification_url = f"{settings.frontend_url}/auth/verify-email?token={token}"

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

    async def send_password_reset_email(self, to_email: str, token: str) -> bool:
        """
        Send password reset link.

        Args:
            to_email: Recipient email
            token: Reset token

        Returns:
            True if sent successfully
        """
        reset_url = f"{settings.frontend_url}/auth/reset-password?token={token}"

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

    async def _send_email(self, to_email: str, subject: str, html_body: str) -> bool:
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
