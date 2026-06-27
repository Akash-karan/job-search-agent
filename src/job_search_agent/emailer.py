from __future__ import annotations

import smtplib
from email.message import EmailMessage

from .config import EmailSettings


def send_email(settings: EmailSettings, subject: str, body: str) -> None:
    settings.validate()
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.from_address
    message["To"] = settings.to_address
    message.set_content(body)

    with smtplib.SMTP(settings.host, settings.port) as smtp:
        smtp.starttls()
        smtp.login(settings.username, settings.password)
        smtp.send_message(message)
