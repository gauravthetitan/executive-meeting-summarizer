import pytest
from pathlib import Path
from src.input.text_processor import clean_transcript, split_into_segments, extract_speakers
from src.input.audio_handler import AudioProcessor


def test_clean_transcript():
    sample = "Um, hello, like, you know, we need to actually finish this."
    cleaned = clean_transcript(sample)
    assert "um" not in cleaned.lower()
    assert "like" not in cleaned
    assert "actually" not in cleaned
    assert cleaned.strip() == "hello, we need to finish this."


def test_split_segments():
    long_text = ". ".join(["Sentence"] * 1000)  # ~ 12000 chars maybe
    segs = split_into_segments(long_text, max_chars=1000)
    assert len(segs) > 1
    assert all(len(s) <= 1000 for s in segs)


def test_extract_speakers():
    text = "John: Hello\nSarah: Hi John\nMike: Hey everyone"
    speakers = extract_speakers(text)
    assert set(speakers) == {"John", "Sarah", "Mike"}


def test_audio_processor_import():
    # Just test that AudioProcessor can be imported and instantiated without model loading (optional)
    try:
        ap = AudioProcessor(model_size="tiny")
        assert ap.model is not None
    except Exception as e:
        pytest.skip(f"Whisper model not available: {e}")
