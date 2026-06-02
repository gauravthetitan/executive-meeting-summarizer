from __future__ import annotations

from pathlib import Path
from typing import Optional
import asyncio

from src.input.text_processor import clean_transcript, split_into_segments
from src.input.audio_handler import AudioProcessor
from src.processing.summarizer import SummaryGenerator, MeetingSummary
from src.output.exporter import Exporter
from src.output.email_sender import EmailSender


class MeetingPipeline:
    """Convenience pipeline to convert input files into meeting summaries.

    The pipeline supports text and audio inputs. Audio transcription is a
    blocking operation (Whisper); to avoid blocking the event loop we run
    transcription in a thread via `asyncio.to_thread`.
    """

    def __init__(self, llm_engine, audio_model: str = "base") -> None:
        self.llm_engine = llm_engine
        self.audio_processor = AudioProcessor(audio_model)
        self.summarizer = SummaryGenerator(llm_engine)

    async def process(self, input_path: str, input_type: str = "auto") -> MeetingSummary:
        """Process an input file (text or audio) and return a MeetingSummary.

        Args:
            input_path: Path to the input file.
            input_type: 'text', 'audio', or 'auto' to detect by extension.
        """
        path = Path(input_path)

        # Auto-detect
        if input_type == "auto":
            if path.suffix.lower() in [".txt", ".md"]:
                input_type = "text"
            elif path.suffix.lower() in [".mp3", ".wav", ".m4a"]:
                input_type = "audio"
            else:
                raise ValueError(f"Unknown file type: {path.suffix}")

        # Get raw transcript
        if input_type == "text":
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read()
        elif input_type == "audio":
            # Run blocking transcription in a thread
            raw = await asyncio.to_thread(self.audio_processor.transcribe, str(path))
        else:
            raise ValueError(f"Invalid input_type: {input_type}")

        # Clean transcript
        cleaned = clean_transcript(raw)

        # Title from filename
        title = path.stem.replace("_", " ").title()

        # Generate summary
        summary = await self.summarizer.generate(cleaned, title=title)

        return summary

    def export_summary(self, summary: MeetingSummary, formats: list | None = None, send_email_to: list | None = None, notion_db: str | None = None, jira_project: str | None = None) -> dict:
        """Export a summary to files and external services.

        formats: list of 'markdown'|'json'|'html'
        send_email_to: list of recipient email addresses
        notion_db: Notion database id (env fallback)
        jira_project: Jira project key (env fallback)
        """
        results = {"files": [], "email": None, "notion": None, "jira": None}

        exporter = Exporter()

        if formats:
            for fmt in formats:
                path = exporter.save_to_file(summary, format=fmt)
                results["files"].append(str(path))

        if send_email_to:
            emailer = EmailSender()
            try:
                ok = emailer.send_summary(summary, send_email_to)
                results["email"] = {"sent": bool(ok)}
            except Exception as e:
                results["email"] = {"error": str(e)}

        if notion_db:
            try:
                resp = exporter.export_to_notion(summary, database_id=notion_db)
                results["notion"] = {"id": resp.get("id")}
            except Exception as e:
                results["notion"] = {"error": str(e)}

        if jira_project:
            try:
                resp = exporter.export_to_jira(summary, project_key=jira_project)
                results["jira"] = {"created": len(resp)}
            except Exception as e:
                results["jira"] = {"error": str(e)}

        return results

    async def process_and_export(self, input_path: str, input_type: str = "auto",
                                  export_formats: list | None = None,
                                  email_recipients: list | None = None,
                                  notion_db: str | None = None,
                                  jira_project: str | None = None) -> MeetingSummary:
        """Process input and perform exports based on provided options."""
        summary = await self.process(input_path, input_type)

        # perform exports synchronously
        self.export_summary(summary, formats=export_formats, send_email_to=email_recipients, notion_db=notion_db, jira_project=jira_project)

        return summary
