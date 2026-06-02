"""Download a small audio sample and demonstrate transcription + cleaning.

Usage: python scripts/transcribe_demo.py

The script will:
- download a short WAV file to `data/raw/sample.wav` if missing
- load Whisper `tiny` model and transcribe
- run `clean_transcript()` and save the cleaned transcript to `data/processed/sample.txt`

Note: Whisper may download the model on first run (internet required).
"""
from pathlib import Path
import urllib.request
import sys
import wave
import math
import struct

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR.mkdir(parents=True, exist_ok=True)

sample_url = "https://www2.cs.uic.edu/~i101/SoundFiles/StarWars60.wav"
sample_path = RAW_DIR / "sample.wav"

if not sample_path.exists():
    print(f"Downloading sample audio to {sample_path}...")
    try:
        urllib.request.urlretrieve(sample_url, sample_path)
        print("Download complete.")
    except Exception as e:
        print(f"Failed to download sample audio: {e}")
        print("Falling back to generating a synthetic speech-like sample.")
        # synthesize a short speech-like wav
        def synth_sample(path: Path, sr: int = 16000):
            # simple formant-style vowel synthesis (no NLP)
            def write_tone(wf, freqs, dur, amp=0.5):
                frames = []
                N = int(sr * dur)
                for n in range(N):
                    t = n / sr
                    sample = 0.0
                    for f, gain in freqs:
                        sample += gain * math.sin(2 * math.pi * f * t)
                    # simple envelope
                    env = 0.5 - 0.5 * math.cos(math.pi * min(1.0, t / 0.02)) if t < 0.02 else 1.0
                    val = int(max(-1.0, min(1.0, amp * sample)) * 32767)
                    frames.append(struct.pack('<h', val))
                wf.writeframes(b''.join(frames))

            with wave.open(str(path), 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                # h (noise)
                write_tone(wf, [(200, 0.02)], 0.05, amp=0.2)
                # "he" vowel-ish (F1~600,F2~1700)
                write_tone(wf, [(600, 0.6), (1700, 0.3)], 0.35, amp=0.9)
                # short transition
                write_tone(wf, [(400, 0.4), (900, 0.3)], 0.2, amp=0.8)
                # "lo" vowel-ish (F1~500,F2~900)
                write_tone(wf, [(500, 0.6), (900, 0.4)], 0.5, amp=0.9)

        try:
            synth_sample(sample_path)
            print(f"Synthetic sample generated at {sample_path}")
        except Exception as ee:
            print(f"Failed to generate synthetic sample: {ee}")
            sys.exit(1)
else:
    print(f"Sample already exists at {sample_path}")

# Transcribe
try:
    # Ensure repo root is importable
    sys.path.insert(0, str(ROOT))
    from src.input.audio_handler import AudioProcessor
    from src.input.text_processor import clean_transcript
except Exception as e:
    print(f"Import error: {e}")
    sys.exit(1)

try:
    ap = AudioProcessor(model_size="tiny")
except Exception as e:
    print(f"Failed to initialize AudioProcessor: {e}")
    sys.exit(1)

print("Transcribing (this may take a while the first time)...")
try:
    text = ap.transcribe(str(sample_path))
    print("Raw transcript:\n", text[:1000])
except Exception as e:
    print(f"Transcription failed: {e}")
    sys.exit(1)

cleaned = clean_transcript(text)
out_file = PROC_DIR / "sample.txt"
out_file.write_text(cleaned, encoding="utf-8")
print(f"Cleaned transcript saved to {out_file}")
print("Sample cleaned transcript (first 500 chars):\n", cleaned[:500])
print("Done.")
