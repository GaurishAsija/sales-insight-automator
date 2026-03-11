from __future__ import annotations

# Sends the generated report to the recipient via a standard SMTP server.
import os
import smtplib
from email.message import EmailMessage


def send_email(email: str, content: str) -> str:
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    email_user = os.getenv("EMAIL_USER")
    email_pass = os.getenv("EMAIL_PASS")

    if not email_user or not email_pass:
        raise ValueError("EMAIL_USER and EMAIL_PASS must be configured.")

    message = EmailMessage()
    message["Subject"] = "Sales Insight Summary"
    message["From"] = email_user
    message["To"] = email
    # The email body contains the AI-generated executive summary.
    message.set_content(content)

    with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
        server.starttls()
        server.login(email_user, email_pass)
        server.send_message(message)

    return f"Email sent successfully to {email}."


def send_summary_email(recipient: str, summary: str, insights: dict | None = None) -> dict:
    # Compatibility wrapper that preserves the earlier response format.
    body = "Sales Insight Summary\n\n" f"{summary}"
    if insights:
        body += f"\n\nCalculated metrics:\n{insights}"

    try:
        message = send_email(recipient, body)
        return {"sent": True, "message": message}
    except Exception as exc:
        return {"sent": False, "message": f"Email delivery failed: {exc}"}
