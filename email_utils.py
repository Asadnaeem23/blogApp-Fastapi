from email.message import EmailMessage
import logging
import smtplib

from jinja2 import Environment, FileSystemLoader, select_autoescape

from config import settings

logger = logging.getLogger(__name__)

template_env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(["html", "xml"]),
)


def send_password_reset_email(email: str, username: str, reset_url: str) -> None:
    html = template_env.get_template("password_reset.html").render(
        username=username,
        reset_url=reset_url,
    )

    if not settings.smtp_host:
        logger.warning("Password reset link for %s: %s", email, reset_url)
        print(f"Password reset link for {email}: {reset_url}")
        return

    message = EmailMessage()
    message["Subject"] = "Reset your FastAPI Blog password"
    message["From"] = settings.smtp_from_email
    message["To"] = email
    message.set_content(
        f"Reset your password using this link: {reset_url}\n\n"
        "If you did not request this reset, you can ignore this email."
    )
    message.add_alternative(html, subtype="html")

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
        if settings.smtp_use_tls:
            smtp.starttls()
        if settings.smtp_username and settings.smtp_password:
            smtp.login(
                settings.smtp_username,
                settings.smtp_password.get_secret_value(),
            )
        smtp.send_message(message)
