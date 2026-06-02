"""Carefully engineered prompt templates for meeting summarization.

These constants are tuned for extracting structured information from
meeting transcripts. They are deliberately explicit about the JSON
formats the LLM should return to make downstream parsing deterministic.
"""

from __future__ import annotations

from typing import Dict


SYSTEM_PROMPT = (
	"You are an executive meeting assistant. Your task is to extract "
	"structured information from meeting transcripts. Be concise, professional, and actionable."
)


ACTION_ITEMS_PROMPT = (
	"Extract all action items from the meeting transcript below.\n\n"
	"For each action item, identify:\n"
	"- Task: what needs to be done\n"
	"- Owner: who is responsible (person's name or role)\n"
	"- Deadline: if mentioned (otherwise \"TBD\")\n\n"
	"Return ONLY a JSON list with this exact format:\n"
	"[\n  {{\"task\": \"...\", \"owner\": \"...\", \"deadline\": \"...\"}},\n  ...\n]\n\n"
	"If no action items, return an empty list [].\n\n"
	"Transcript:\n{transcript}"
)


DECISIONS_PROMPT = (
	"Extract key decisions made in this meeting. A decision is a conclusion or "
	"agreement reached by the group.\n\n"
	"Return as a JSON list of strings: [\"Decision 1\", \"Decision 2\", ...]\n\n"
	"If no clear decisions, return an empty list [].\n\n"
	"Transcript:\n{transcript}"
)


SUMMARY_PROMPT = (
	"Write a concise executive summary of the following meeting transcript (max 150 words). "
	"Focus on:\n- Main purpose of the meeting\n- Key discussion points\n- Critical outcomes\n\n"
	"Do not include action items (they will be listed separately).\n\n"
	"Transcript:\n{transcript}"
)


TOPICS_PROMPT = (
	"Identify the main topics discussed in this meeting. Return as a JSON list of strings (max 7 topics).\n\n"
	"Example: [\"Budget planning\", \"Product roadmap\", \"Marketing strategy\"]\n\n"
	"Transcript:\n{transcript}"
)


SENTIMENT_PROMPT = (
	"Analyze the overall sentiment of the meeting transcript. Return a score from -1.0 (very negative) to +1.0 (very positive). Also provide a brief reason.\n\n"
	"Return as JSON: {{\"score\": 0.5, \"reason\": \"Mostly positive with some concerns about timeline\"}}\n\n"
	"Transcript:\n{transcript}"
)


COMBINED_SUMMARY_PROMPT = (
	"You are given a meeting transcript. Extract the following in JSON format:\n"
	"{{\n  \"summary\": \"executive summary (max 150 words)\",\n"
	"  \"decisions\": [\"decision text\", ...],\n"
	"  \"action_items\": [{{\"task\": \"...\", \"owner\": \"...\", \"deadline\": \"...\"}}, ...],\n"
	"  \"topics\": [\"topic1\", \"topic2\", ...],\n"
	"  \"sentiment\": {{\"score\": float, \"reason\": \"...\"}}\n}}\n\n"
	"Transcript:\n{transcript}"
)


def render_prompt(template: str, transcript: str, context: Dict[str, str] | None = None) -> str:
	"""Return a formatted prompt by injecting the transcript (and optional context).

	The `template` should contain a `{transcript}` placeholder. Context is
	appended to the prompt when provided to give the model additional hints.
	"""
	base = template.format(transcript=transcript)
	if context:
		ctx_lines = "\n".join(f"{k}: {v}" for k, v in context.items())
		return f"{base}\n\nContext:\n{ctx_lines}"
	return base


