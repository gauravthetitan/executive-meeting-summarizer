import pytest
from src.processing.summarizer import MeetingSummary
from src.output.formatter import to_markdown, to_json, to_html
from src.output.exporter import Exporter
from pathlib import Path


@pytest.fixture
def sample_summary():
    return MeetingSummary(
        title="Test Meeting",
        date="2025-01-15",
        duration_minutes=30,
        attendees=["Alice", "Bob"],
        summary_paragraph="We discussed the roadmap.",
        key_decisions=["Launch in Q2"],
        action_items=[{"task": "Write report", "owner": "Alice", "deadline": "Friday"}],
        topics_covered=["Roadmap", "Budget"],
        sentiment_score=0.8,
        sentiment_reason="Positive and collaborative",
    )


def test_markdown_output(sample_summary):
    md = to_markdown(sample_summary)
    assert "Test Meeting" in md
    assert "Write report" in md
    assert "0.80" in md or "0.8" in md


def test_json_output(sample_summary):
    json_str = to_json(sample_summary)
    import json
    data = json.loads(json_str)
    assert data["title"] == "Test Meeting"
    assert len(data["action_items"]) == 1


def test_html_output(sample_summary):
    html = to_html(sample_summary)
    assert "<h1>" in html
    assert "Alice" in html
    assert "positive" in html.lower()


def test_exporter_save(tmp_path, sample_summary):
    exporter = Exporter(output_dir=str(tmp_path))
    path = exporter.save_to_file(sample_summary, format="markdown")
    assert path.exists()
    assert path.suffix == ".md"
