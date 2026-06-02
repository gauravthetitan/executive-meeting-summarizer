from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional
import json
import re

from .llm_engine import OllamaEngine
from . import prompt_templates as prompts


@dataclass
class MeetingSummary:
    title: str
    date: str
    duration_minutes: int
    attendees: List[str]
    summary_paragraph: str
    key_decisions: List[str]
    action_items: List[Dict[str, str]]
    topics_covered: List[str]
    sentiment_score: float
    sentiment_reason: str

    def to_dict(self) -> dict:
        return asdict(self)


class SummaryGenerator:
    """Orchestrates calls to an LLM engine to produce a structured meeting summary.

    The implementation aims to keep a single, deterministic LLM call by using
    `prompts.COMBINED_SUMMARY_PROMPT`. Parsing is defensive: if JSON cannot be
    decoded, a minimal fallback structure is returned.
    """

    def __init__(self, llm_engine: OllamaEngine) -> None:
        self.llm = llm_engine

    async def generate(self, transcript: str, title: str = "Meeting", date: str = "", duration: int = 60, attendees: Optional[List[str]] = None) -> MeetingSummary:
        """Generate a `MeetingSummary` from a transcript.

        Args:
            transcript: Raw or cleaned meeting transcript.
            title: Meeting title.
            date: Meeting date string.
            duration: Duration in minutes.
            attendees: Optional list of attendee names.

        Returns:
            MeetingSummary dataclass populated from the model output.
        """
        if attendees is None:
            attendees = []

        # Truncate large transcripts to a conservative character budget
        if len(transcript) > 12000:
            transcript = transcript[:12000] + "\n...[truncated]"

        prompt = prompts.COMBINED_SUMMARY_PROMPT.format(transcript=transcript)

        response = await self.llm.generate(prompt, temperature=0.3, max_tokens=2000)

        json_str = self._extract_json(response)

        try:
            data = json.loads(json_str)
        except json.JSONDecodeError:
            data = {
                "summary": "Failed to parse LLM output. Please review transcript.",
                "decisions": [],
                "action_items": [],
                "topics": [],
                "sentiment": {"score": 0.0, "reason": "Parse error"},
            }

        return MeetingSummary(
            title=title,
            date=date or self._get_today_date(),
            duration_minutes=duration,
            attendees=attendees,
            summary_paragraph=data.get("summary", ""),
            key_decisions=data.get("decisions", []),
            action_items=data.get("action_items", []),
            topics_covered=data.get("topics", []),
            sentiment_score=(data.get("sentiment") or {}).get("score", 0.0),
            sentiment_reason=(data.get("sentiment") or {}).get("reason", ""),
        )

    async def extract_actions_only(self, transcript: str) -> List[Dict[str, str]]:
        """Extract only action items from a transcript using a targeted prompt."""
        prompt = prompts.ACTION_ITEMS_PROMPT.format(transcript=transcript[:8000])
        response = await self.llm.generate(prompt, temperature=0.2)
        json_str = self._extract_json(response)
        try:
            return json.loads(json_str)
        except Exception:
            return []

    def _extract_json(self, text: str) -> str:
        """Extract the first JSON object or array from `text`.

        Handles common wrapper formats such as fenced code blocks.
        """
        if not text:
            return ""

        # Strip markdown code fences containing json
        match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', text, re.DOTALL)
        if match:
            text = match.group(1)

        # Find first JSON structure
        start_idx = -1
        if "{" in text:
            start_idx = text.find("{")
            end_idx = text.rfind("}")
        elif "[" in text:
            start_idx = text.find("[")
            end_idx = text.rfind("]")
        else:
            return text.strip()

        if start_idx != -1 and end_idx != -1 and end_idx >= start_idx:
            return text[start_idx:end_idx + 1]
        return text.strip()

    def _get_today_date(self) -> str:
        from datetime import datetime

        return datetime.now().strftime("%Y-%m-%d")
"""Summarizer — orchestrates LLM calls to produce the structured summary.

Phase 0: placeholder. Implementation arrives in a later phase.
"""
