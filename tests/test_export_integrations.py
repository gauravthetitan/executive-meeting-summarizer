import os
import json
import pytest

from src.processing.summarizer import MeetingSummary
from src.output.exporter import Exporter
from src.output.email_sender import EmailSender


@pytest.fixture
def sample_summary():
    return MeetingSummary(
        title="Integration Meeting",
        date="2026-01-01",
        duration_minutes=45,
        attendees=["Alice"],
        summary_paragraph="Integration test",
        key_decisions=[],
        action_items=[{"task": "Do thing", "owner": "Alice", "deadline": "Tomorrow"}],
        topics_covered=[],
        sentiment_score=0.1,
        sentiment_reason="ok",
    )


def test_export_to_notion_monkeypatch(monkeypatch, sample_summary):
    calls = {}

    class FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"id": "fake-page-id"}

    def fake_post(url, headers=None, json=None):
        calls['url'] = url
        calls['json'] = json
        return FakeResp()

    monkeypatch.setenv('NOTION_TOKEN', 'x')
    monkeypatch.setenv('NOTION_DATABASE_ID', 'dbid')
    monkeypatch.setattr('requests.post', fake_post)

    exporter = Exporter()
    resp = exporter.export_to_notion(sample_summary)
    assert resp.get('id') == 'fake-page-id'


def test_export_to_jira_monkeypatch(monkeypatch, sample_summary):
    class FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"key": "PROJ-1"}

    def fake_post(url, json=None, headers=None, auth=None):
        return FakeResp()

    monkeypatch.setenv('JIRA_URL', 'https://example.atlassian.net')
    monkeypatch.setenv('JIRA_TOKEN', 'token')
    monkeypatch.setenv('JIRA_EMAIL', 'e@example.com')
    monkeypatch.setenv('JIRA_PROJECT_KEY', 'PROJ')
    monkeypatch.setattr('requests.post', fake_post)

    exporter = Exporter()
    created = exporter.export_to_jira(sample_summary, project_key='PROJ')
    assert isinstance(created, list)


def test_email_sender_monkeypatch(monkeypatch, sample_summary):
    sent = {}

    class FakeSMTP:
        def __init__(self, server, port):
            sent['server'] = (server, port)

        def starttls(self):
            sent['starttls'] = True

        def login(self, user, password):
            sent['login'] = (user, password)

        def sendmail(self, frm, to_addrs, msg):
            sent['sendmail'] = (frm, to_addrs)

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    monkeypatch.setenv('SMTP_USER', 'me@example.com')
    monkeypatch.setenv('SMTP_PASSWORD', 'pass')
    monkeypatch.setattr('smtplib.SMTP', FakeSMTP)

    sender = EmailSender(smtp_server='smtp.test', smtp_port=587)
    ok = sender.send_summary(sample_summary, ['you@example.com'])
    assert ok is True
