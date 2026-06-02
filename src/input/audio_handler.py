"""Audio handler — transcribe audio files using OpenAI Whisper.

This module provides `AudioProcessor`, a thin wrapper around the `whisper`
package that supports `.mp3`, `.wav`, and `.m4a` inputs. For `.m4a` files we
optionally convert to WAV via `ffmpeg` for compatibility.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, List, Dict, Any
import tempfile
import subprocess

try:
	import whisper
except Exception:  # pragma: no cover - runtime dependency
	whisper = None


class AudioProcessor:
	"""Transcribe audio files using Whisper.

	Example:
		ap = AudioProcessor(model_size="base")
		text = ap.transcribe("meeting.wav")
	"""

	def __init__(self, model_size: str = "base") -> None:
		if whisper is None:
			raise RuntimeError("whisper package not available. Install openai-whisper")
		self.model = whisper.load_model(model_size)

	def transcribe(self, audio_path: str, language: Optional[str] = None) -> str:
		"""Transcribe an audio file to plain text.

		Args:
			audio_path: Path to audio file (.wav, .mp3, .m4a).
			language: Optional language code hint for Whisper.

		Returns:
			Transcribed text.

		Raises:
			ValueError: unsupported file extension.
			RuntimeError: ffmpeg conversion or transcription failures.
		"""
		path = Path(audio_path)
		if path.suffix.lower() not in [".wav", ".mp3", ".m4a"]:
			raise ValueError(f"Unsupported audio format: {path.suffix}")

		temp_wav: Optional[str] = None
		try:
			target_path = str(path)
			if path.suffix.lower() == ".m4a":
				# Convert .m4a to wav using ffmpeg for maximum compatibility
				with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
					temp_wav = tmp.name
				cmd = [
					"ffmpeg",
					"-y",
					"-i",
					str(path),
					"-acodec",
					"pcm_s16le",
					"-ar",
					"16000",
					temp_wav,
				]
				try:
					subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
				except subprocess.CalledProcessError as e:
					raise RuntimeError(f"ffmpeg conversion failed: {e}")
				target_path = temp_wav

			# Whisper transcribe
			kwargs: Dict[str, Any] = {}
			if language:
				kwargs["language"] = language
			# the 'task' arg is optional; whisper defaults to 'transcribe'
			result = self.model.transcribe(target_path, **kwargs)
			return result.get("text", "").strip()

		finally:
			if temp_wav:
				try:
					Path(temp_wav).unlink(missing_ok=True)
				except Exception:
					pass

	def transcribe_with_timestamps(self, audio_path: str) -> List[Dict[str, Any]]:
		"""Return transcription segments including timestamps.

		Note: `word_timestamps` support depends on the installed whisper
		version. This method returns the `segments` list from Whisper's
		transcription output.
		"""
		path = Path(audio_path)
		if path.suffix.lower() not in [".wav", ".mp3", ".m4a"]:
			raise ValueError(f"Unsupported audio format: {path.suffix}")

		kwargs: Dict[str, Any] = {"word_timestamps": True}
		result = self.model.transcribe(str(path), **kwargs)
		return result.get("segments", [])

