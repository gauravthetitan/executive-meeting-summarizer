"""Text processor — normalize and clean raw transcript text.

This module provides lightweight, deterministic text-cleaning helpers used
to prepare meeting transcripts for the summarization pipeline. The goal is
to remove common filler words, fix spacing and punctuation, split long
transcripts into manageable segments, and identify speaker labels.
"""

from __future__ import annotations

import re
from typing import List


def clean_transcript(text: str) -> str:
	"""Clean transcript text.

	Operations performed:
	- Remove common filler words (case-insensitive).
	- Remove leading 'so' at the start of sentences.
	- Collapse repeated whitespace to a single space.
	- Reduce repeated punctuation (e.g. "!!!" -> "!").
	- Trim leading/trailing whitespace.

	Args:
		text: Raw transcript string.

	Returns:
		Cleaned transcript string.
	"""
	if not text:
		return ""

	# Remove common fillers (word boundaries, case-insensitive)
	fillers = r"\b(um|uh|like|you know|actually|basically)\b"
	text = re.sub(fillers, "", text, flags=re.IGNORECASE)

	# Remove 'so' at the start of the document
	text = re.sub(r'^\s*so\s+', '', text, flags=re.IGNORECASE)
	# Remove 'so' after sentence-ending punctuation (e.g., ". so" -> ". ")
	text = re.sub(r'([.!?])\s+so\s+', r'\1 ', text, flags=re.IGNORECASE)

	# Replace multiple spaces/newlines/tabs with a single space
	text = re.sub(r'\s+', ' ', text)

	# Remove repeated punctuation (e.g., '!!!' -> '!')
	text = re.sub(r'([!?.])\1+', r'\1', text)

	# Clean up leftover commas and extra spaces from removed fillers
	text = re.sub(r'\s+,', ',', text)
	text = re.sub(r'(,\s*){2,}', ', ', text)
	text = re.sub(r'^[,\s]+', '', text)
	text = re.sub(r'\s{2,}', ' ', text)

	# Trim
	return text.strip()


def split_into_segments(text: str, max_chars: int = 12000) -> List[str]:
	"""Split a long transcript into segments respecting sentence boundaries.

	Splits on sentence boundaries (a simple heuristic) and accumulates
	sentences until `max_chars` would be exceeded, at which point a new
	segment begins. If a single sentence is longer than `max_chars`, it is
	force-split at word boundaries.
	"""
	if not text:
		return []

	# Crude sentence split: punctuation followed by whitespace and capital letter
	sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])", text)

	segments: List[str] = []
	current = ""

	for sent in sentences:
		sent = sent.strip()
		if not sent:
			continue
		if len(current) + len(sent) + 1 <= max_chars:
			current = (current + ' ' + sent).strip()
		else:
			if current:
				segments.append(current)
			# If the sentence itself is too large, chunk it
			if len(sent) > max_chars:
				start = 0
				while start < len(sent):
					part = sent[start:start + max_chars]
					# try to cut at last space
					if len(part) == max_chars and ' ' in part:
						cut = part.rfind(' ')
						segments.append(part[:cut].strip())
						start += cut
					else:
						segments.append(part.strip())
						start += max_chars
				current = ""
			else:
				current = sent

	if current:
		segments.append(current)

	return segments


def extract_speakers(text: str) -> List[str]:
	"""Identify unique speaker labels like "John:" or "Speaker 1:".

	Returns a list of unique speaker identifiers in the order they first
	appear.
	"""
	pattern = r'^([A-Z][A-Za-z0-9]+(?:\s+[A-Z][A-Za-z0-9]+)*):'
	matches = re.findall(pattern, text, flags=re.MULTILINE)
	seen: List[str] = []
	for m in matches:
		if m not in seen:
			seen.append(m)
	return seen


def normalize_speaker_labels(text: str) -> str:
	"""Normalize speaker labels if necessary.

	Placeholder implementation: currently returns text unchanged. This
	function is provided so downstream code can call it and later be
	extended to map full names to first names or canonical roles.
	"""
	return text

