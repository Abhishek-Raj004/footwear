import logging
import smtplib
from email.message import EmailMessage

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def send_email(self, to_email: str, subject: str, html: str) -> None:
        msg = EmailMessage()
        msg["From"] = self.settings.smtp_from_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(html, subtype="html")

        try:
            with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port, timeout=10) as server:
                if self.settings.smtp_use_tls:
                    server.starttls()
                if self.settings.smtp_username and self.settings.smtp_password:
                    server.login(self.settings.smtp_username, self.settings.smtp_password)
                server.send_message(msg)
        except Exception:  # pragma: no cover
            logger.info("Email delivery fallback | to=%s | subject=%s | body=%s", to_email, subject, html)

    def send_verification_email(self, to_email: str, verification_url: str) -> None:
        self.send_email(
            to_email,
            "Verify Your Footwear Store Account",
            f"<p>Welcome!</p><p>Please verify your email by clicking "
            f"<a href='{verification_url}'>this activation link</a>.</p>",
        )

    def send_password_reset_email(self, to_email: str, reset_url: str) -> None:
        self.send_email(
            to_email,
            "Reset Your Footwear Store Password",
            f"<p>Use this secure reset link: <a href='{reset_url}'>Reset Password</a>.</p>",
        )

    def send_employee_activation_email(self, to_email: str, activation_url: str) -> None:
        self.send_email(
            to_email,
            "Employee Account Activation",
            f"<p>Your employee account is ready.</p><p>Activate it using "
            f"<a href='{activation_url}'>this link</a>.</p>",
        )
