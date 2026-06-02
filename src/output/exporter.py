import os
import json
from pathlib import Path
from typing import Optional, List, Dict, Any

from src.processing.summarizer import MeetingSummary
from src.output.formatter import to_markdown, to_json, to_html


class Exporter:
    def __init__(self, output_dir: str = "data/summaries"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_to_file(self, summary: MeetingSummary, format: str = "markdown", filename: Optional[str] = None) -> Path:
        """
        Save summary to a file in the output directory.
        format: 'markdown', 'json', 'html'
        Returns the saved file path.
        """
        if format == "markdown":
            content = to_markdown(summary)
            ext = ".md"
        elif format == "json":
            content = to_json(summary)
            ext = ".json"
        elif format == "html":
            content = to_html(summary)
            ext = ".html"
        else:
            raise ValueError(f"Unsupported format: {format}")

        if filename is None:
            safe_title = "".join(c for c in summary.title if c.isalnum() or c in (' ', '_')).replace(' ', '_')
            filename = f"{safe_title}_{summary.date}{ext}"
        else:
            if not filename.endswith(ext):
                filename += ext

        filepath = self.output_dir / filename
        filepath.write_text(content, encoding='utf-8')
        return filepath

    def send_email(self, summary: MeetingSummary, to_addrs: List[str], subject: Optional[str] = None, smtp_user: Optional[str] = None, smtp_pass: Optional[str] = None, as_html: bool = False) -> Dict[str, Any]:
        """
        Send the executive summary via SMTP (Gmail recommended with app-password).
        Environment variables: GMAIL_USER, GMAIL_PASSWORD (optional if passed).
        Returns a dict with status info.
        """
        import smtplib
        from email.message import EmailMessage
        import ssl

        user = smtp_user or os.getenv("GMAIL_USER")
        password = smtp_pass or os.getenv("GMAIL_PASSWORD")
        if not user or not password:
            raise ValueError("GMAIL_USER and GMAIL_PASSWORD must be set (or passed) to send email")

        if subject is None:
            subject = f"Meeting Summary: {summary.title}"

        msg = EmailMessage()
        msg["From"] = user
        msg["To"] = ", ".join(to_addrs)
        msg["Subject"] = subject

        if as_html:
            msg.set_content(to_markdown(summary))
            msg.add_alternative(to_html(summary), subtype='html')
        else:
            msg.set_content(to_markdown(summary))

        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(user, password)
            server.send_message(msg)

        return {"status": "sent", "to": to_addrs}

    def export_to_notion(self, summary: MeetingSummary, database_id: Optional[str] = None, api_token: Optional[str] = None) -> Dict[str, Any]:
        """
        Export summary to Notion database.
        Requires NOTION_TOKEN and NOTION_DATABASE_ID in environment if not provided.
        Returns the Notion API response as dict.
        """
        import requests

        token = api_token or os.getenv("NOTION_TOKEN")
        if not token:
            raise ValueError("NOTION_TOKEN not set. Please add to environment or pass api_token.")

        db_id = database_id or os.getenv("NOTION_DATABASE_ID")
        if not db_id:
            raise ValueError("NOTION_DATABASE_ID not set.")

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28",
        }

        summary_text = summary.summary_paragraph or ""
        payload = {
            "parent": {"database_id": db_id},
            "properties": {
                "Title": {"title": [{"text": {"content": summary.title}}]},
                "Date": {"date": {"start": summary.date}},
                "Action Items": {"rich_text": [{"text": {"content": f"{len(summary.action_items)} items"}}]},
                "Summary": {"rich_text": [{"text": {"content": summary_text[:2000]}}]},
            },
        }

        resp = requests.post("https://api.notion.com/v1/pages", headers=headers, json=payload)
        resp.raise_for_status()
        return resp.json()

    def export_to_jira(self, summary: MeetingSummary, project_key: str, issue_type: str = "Task") -> List[Dict[str, Any]]:
        """
        Create Jira issues for each action item.
        Requires JIRA_URL and JIRA_TOKEN (and optionally JIRA_EMAIL) in environment.
        Returns a list of created issue responses.
        """
        import requests
        from requests.auth import HTTPBasicAuth

        jira_url = os.getenv("JIRA_URL")
        jira_token = os.getenv("JIRA_TOKEN")
        jira_email = os.getenv("JIRA_EMAIL")

        if not jira_url or not (jira_token or jira_email):
            raise ValueError("Missing JIRA_URL and JIRA_TOKEN/JIRA_EMAIL in environment.")

        auth = None
        if jira_email and jira_token:
            auth = HTTPBasicAuth(jira_email, jira_token)

        headers = {"Accept": "application/json", "Content-Type": "application/json"}

        created = []
        for item in summary.action_items:
            task = item.get("task", "Untitled action")
            owner = item.get("owner", "Unassigned")
            deadline = item.get("deadline", "")
            description = f"From meeting: {summary.title}\nOwner: {owner}\nDeadline: {deadline}\n\n{summary.summary_paragraph[:1000]}"

            payload = {
                "fields": {
                    "project": {"key": project_key},
                    "summary": f"[Meeting Action] {task[:200]}",
                    "description": description,
                    "issuetype": {"name": issue_type},
                }
            }

            resp = requests.post(f"{jira_url}/rest/api/2/issue", json=payload, headers=headers, auth=auth)
            resp.raise_for_status()
            created.append(resp.json())

        return created
"""Exporter — persist summaries to disk and optional cloud destinations.

Phase 0: placeholder. Implementation arrives in a later phase.
"""
