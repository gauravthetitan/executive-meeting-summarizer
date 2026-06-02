import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import List, Optional
import os

from src.processing.summarizer import MeetingSummary
from src.output.formatter import to_html


class EmailSender:
    def __init__(self, smtp_server: str = "smtp.gmail.com", smtp_port: int = 587):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = None
        self.password = None

    def configure(self, username: str, password: str):
        self.username = username
        self.password = password

    def send_summary(self, summary: MeetingSummary, recipients: List[str], subject: Optional[str] = None) -> bool:
        """
        Send summary as HTML email.
        Requires SMTP credentials to be set (either via configure or environment).
        Returns True if sent successfully.
        """
        if not self.username:
            self.username = os.getenv("SMTP_USER")
            self.password = os.getenv("SMTP_PASSWORD")

        if not self.username or not self.password:
            raise ValueError("SMTP credentials not set. Use configure() or set SMTP_USER and SMTP_PASSWORD in .env")

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject or f"Meeting Summary: {summary.title}"
        msg["From"] = self.username
        msg["To"] = ", ".join(recipients)

        html_content = to_html(summary)
        part = MIMEText(html_content, "html")
        msg.attach(part)

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.sendmail(self.username, recipients, msg.as_string())
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
"""Email sender — deliver summaries via SMTP.

Phase 0: placeholder. Implementation arrives in a later phase.
"""
