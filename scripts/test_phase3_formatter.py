import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.processing.summarizer import MeetingSummary
from src.output.formatter import to_markdown, to_json, to_html


MODEL = "gemma4"


def main():
    print(f"Using model: {MODEL}")
    sample_path = os.path.join(ROOT, "data", "summaries", "sample-speech-1m-summary.json")
    with open(sample_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Normalize keys for MeetingSummary
    ms = MeetingSummary(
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

    out_dir = os.path.join(ROOT, "data", "processed")
    os.makedirs(out_dir, exist_ok=True)

    md = to_markdown(ms)
    html = to_html(ms)
    j = to_json(ms, pretty=True)

    md_path = os.path.join(out_dir, "sample-speech-1m-summary.md")
    html_path = os.path.join(out_dir, "sample-speech-1m-summary.html")
    json_path = os.path.join(out_dir, "sample-speech-1m-summary.json")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(j)

    print("Wrote:")
    print(" -", md_path)
    print(" -", html_path)
    print(" -", json_path)


if __name__ == "__main__":
    main()
