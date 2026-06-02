#!/usr/bin/env python3
"""Executive Meeting Summarizer - CLI entry point with export options"""

import asyncio
import argparse
from src.pipeline import MeetingPipeline
from src.processing.llm_engine import OllamaEngine


async def run():
    parser = argparse.ArgumentParser(description="Meeting Summarizer with Export")
    parser.add_argument("input", help="Path to transcript or audio file")
    parser.add_argument("--type", choices=["text", "audio", "auto"], default="auto")
    parser.add_argument("--format", nargs="+", choices=["markdown", "json", "html"], help="Export formats")
    parser.add_argument("--email", nargs="+", help="Email recipients")
    parser.add_argument("--notion-db", help="Notion database ID")
    parser.add_argument("--jira-project", help="Jira project key")
    args = parser.parse_args()

    llm = await OllamaEngine.create()
    try:
        pipeline = MeetingPipeline(llm)
        summary = await pipeline.process_and_export(
            args.input, args.type,
            export_formats=args.format,
            email_recipients=args.email,
            notion_db=args.notion_db,
            jira_project=args.jira_project,
        )

        print(f"\n✅ Summary generated for: {summary.title}")
        print("📄 Saved outputs to data/summaries/")
    finally:
        await llm.close()


if __name__ == "__main__":
    asyncio.run(run())
