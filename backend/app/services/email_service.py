import smtplib
import ssl
from email.message import EmailMessage
from urllib.parse import quote

from app.config.settings import settings


def _send_email(message: EmailMessage) -> None:
    if not settings.smtp_host:
        raise RuntimeError("Email delivery is not configured.")
    if settings.smtp_use_ssl and settings.smtp_starttls:
        raise RuntimeError("SMTP SSL and STARTTLS cannot both be enabled.")
    if bool(settings.smtp_username) != bool(settings.smtp_password):
        raise RuntimeError("Both SMTP username and password must be configured.")

    if settings.smtp_use_ssl:
        client = smtplib.SMTP_SSL(
            settings.smtp_host,
            settings.smtp_port,
            timeout=10,
            context=ssl.create_default_context(),
        )
    else:
        client = smtplib.SMTP(
            settings.smtp_host,
            settings.smtp_port,
            timeout=10,
        )

    with client:
        if settings.smtp_starttls:
            client.starttls(context=ssl.create_default_context())
        if settings.smtp_username and settings.smtp_password:
            client.login(settings.smtp_username, settings.smtp_password)
        client.send_message(message)


def send_verification_email(email: str, token: str) -> None:
    verification_url = (
        f"{settings.frontend_url.rstrip('/')}/verify-email"
        f"?token={quote(token)}"
    )
    message = EmailMessage()
    message["Subject"] = "Verify your Inventory Copilot account"
    message["From"] = settings.smtp_from_address
    message["To"] = email
    message.set_content(
        "Verify your Inventory Copilot account using this link:\n\n"
        f"{verification_url}\n\n"
        f"This link expires in {settings.email_verification_token_minutes} minutes."
    )

    _send_email(message)


def send_password_reset_email(email: str, token: str) -> None:
    reset_url = (
        f"{settings.frontend_url.rstrip('/')}/reset-password"
        f"?token={quote(token)}"
    )
    message = EmailMessage()
    message["Subject"] = "Reset your Inventory Copilot password"
    message["From"] = settings.smtp_from_address
    message["To"] = email
    message.set_content(
        "Reset your Inventory Copilot password using this link:\n\n"
        f"{reset_url}\n\n"
        f"This link expires in {settings.password_reset_token_minutes} minutes."
    )

    _send_email(message)
