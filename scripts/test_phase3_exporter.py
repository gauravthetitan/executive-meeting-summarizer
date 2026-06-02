import os
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.processing.summarizer import MeetingSummary
from src.output.exporter import Exporter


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

    exporter = Exporter(output_dir=str(ROOT / "data" / "processed"))

    md_path = exporter.save_to_file(summary, format="markdown")
    html_path = exporter.save_to_file(summary, format="html")
    json_path = exporter.save_to_file(summary, format="json")

    print("Saved files:")
    print(" -", md_path)
    print(" -", html_path)
    print(" -", json_path)

    # Attempt Notion export if credentials set
    if os.getenv("NOTION_TOKEN") and os.getenv("NOTION_DATABASE_ID"):
        try:
            resp = exporter.export_to_notion(summary)
            print("Notion export succeeded:", resp.get("id"))
        except Exception as e:
            print("Notion export failed:", e)
    else:
        print("Skipping Notion export (NOTION_TOKEN or NOTION_DATABASE_ID not set)")

    # Attempt Jira export if credentials set
    if os.getenv("JIRA_URL") and (os.getenv("JIRA_TOKEN") or (os.getenv("JIRA_EMAIL") and os.getenv("JIRA_TOKEN"))):
        try:
            resp = exporter.export_to_jira(summary, project_key=os.getenv("JIRA_PROJECT_KEY", "TEST"))
            print(f"Jira created {len(resp)} issues")
        except Exception as e:
            print("Jira export failed:", e)
    else:
        print("Skipping Jira export (JIRA_URL or JIRA_TOKEN/JIRA_EMAIL not set)")

    # Attempt email send if creds set
    if os.getenv("GMAIL_USER") and os.getenv("GMAIL_PASSWORD") and os.getenv("EMAIL_TO"):
        try:
            tos = [a.strip() for a in os.getenv("EMAIL_TO").split(",")]
            resp = exporter.send_email(summary, tos, as_html=True)
            print("Email sent:", resp)
        except Exception as e:
            print("Email send failed:", e)
    else:
        print("Skipping email send (GMAIL_USER/GMAIL_PASSWORD/EMAIL_TO not set)")


if __name__ == "__main__":
    main()
