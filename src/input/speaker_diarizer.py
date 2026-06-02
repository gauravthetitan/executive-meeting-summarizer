"""Simple rule-based speaker diarizer utilities.

This module implements a lightweight, deterministic diarizer that works
when transcripts already include speaker labels like "Name: utterance".
If no labels are present, it falls back to a single `Unknown` speaker.
"""

from __future__ import annotations

import re
from typing import List, Tuple


class SimpleDiarizer:
	"""Basic speaker diarization utilities.

	The class provides two helpers:
	- `extract_speaker_turns` parses labeled transcripts into (speaker, utterance) tuples.
	- `add_speaker_labels` adds a default speaker label when none is present.
	"""

	@staticmethod
	def extract_speaker_turns(text: str) -> List[Tuple[str, str]]:
		"""Return a list of (speaker, utterance) tuples from the transcript.

		The regex looks for lines starting with a label followed by a colon,
		then captures everything until the next label or end-of-text. If no
		labels are found, the entire text is returned as one `Unknown` turn.
		"""
		pattern = r'^([A-Za-z0-9][A-Za-z0-9\s]+?):\s*(.*?)(?=(?:^[A-Za-z0-9][A-Za-z0-9\s]+?:)|$)'
		matches = re.findall(pattern, text, flags=re.MULTILINE | re.DOTALL)
		if not matches:
			return [("Unknown", text.strip())]
		turns: List[Tuple[str, str]] = []
		for speaker, utterance in matches:
			sp = speaker.strip()
			ut = utterance.strip()
			if ut:
				turns.append((sp, ut))
		return turns

	@staticmethod
	def add_speaker_labels(text: str, default_speaker: str = "Speaker") -> str:
		"""If the transcript lacks explicit labels, prepend a default label.

		This is a conservative helper; it only adds a label when no colon is
		found in the first 100 characters.
		"""
		if ":" not in text[:100]:
			return f"{default_speaker}: {text}"
		return text

