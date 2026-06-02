"""Transcribe a given audio file and save cleaned transcript to data/summaries.

Usage: python scripts/transcribe_file.py path/to/audio.wav [model_size]

Example:
  python scripts/transcribe_file.py data/raw/sample-speech-1m.wav tiny
"""
import sys
from pathlib import Path

if len(sys.argv) < 2:
    print("Usage: python scripts/transcribe_file.py path/to/audio.wav [model_size]")
    sys.exit(1)

audio_path = Path(sys.argv[1])
model_size = sys.argv[2] if len(sys.argv) > 2 else "tiny"

ROOT = Path(__file__).resolve().parents[1]
# ensure imports work
sys.path.insert(0, str(ROOT))

from src.input.audio_handler import AudioProcessor
from src.input.text_processor import clean_transcript

if not audio_path.exists():
    print(f"Audio file not found: {audio_path}")
    sys.exit(1)

summaries_dir = ROOT / "data" / "summaries"
summaries_dir.mkdir(parents=True, exist_ok=True)

print(f"Loading Whisper model '{model_size}' and transcribing {audio_path}...")
try:
    ap = AudioProcessor(model_size=model_size)
    raw = ap.transcribe(str(audio_path))
except Exception as e:
    print(f"Transcription failed: {e}")
    sys.exit(1)

cleaned = clean_transcript(raw)
out_file = summaries_dir / (audio_path.stem + ".txt")
out_file.write_text(cleaned, encoding="utf-8")
print(f"Saved cleaned transcript to {out_file}")
print("Excerpt:\n", cleaned[:1000])
