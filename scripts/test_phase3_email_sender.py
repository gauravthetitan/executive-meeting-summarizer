import os
import sys
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.processing.summarizer import MeetingSummary
from src.output.email_sender import EmailSender


def load_sample():
    p = ROOT / "data" / "summaries" / "sample-speech-1m-summary.json"
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    data = load_sample()
    summary = MeetingSummary(
        title=data.get("title", "Meeting"),
        date=data.get("date", ""),
        duration_minutes=data.get("duration_minutes", 0),
        attendees=data.get("attendees", []),
        summary_paragraph=data.get("summary_paragraph", ""),
        key_decisions=data.get("key_decisions", []),
        action_items=data.get("action_items", []),
        topics_covered=data.get("topics_covered", []),
        sentiment_score=data.get("sentiment_score", 0.0),
        sentiment_reason=data.get("sentiment_reason", ""),
    )

    sender = EmailSender()

    # Prefer explicit env vars for test
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    recipients = os.getenv("EMAIL_TO")

    if not (smtp_user and smtp_pass and recipients):
        print("Skipping send: SMTP_USER, SMTP_PASSWORD, or EMAIL_TO not set")
        return

    sender.configure(smtp_user, smtp_pass)
    tos = [r.strip() for r in recipients.split(",")]
    ok = sender.send_summary(summary, tos)
    print("Email send result:", ok)


if __name__ == "__main__":
    main()
