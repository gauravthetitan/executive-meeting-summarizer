#!/usr/bin/env python3
"""Phase 0 verification tests for the repository scaffold."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def test_directories_exist():
    dirs = [
        "src",
        "src/input",
        "src/output",
        "src/processing",
        "src/utils",
        "src/web",
        "data/raw",
        "data/processed",
        "data/summaries",
        "logs",
    ]
    for d in dirs:
        p = ROOT / d
        assert p.exists() and p.is_dir(), f"Missing directory: {p}"

def test_requirements_parseable():
    req = ROOT / "requirements.txt"
    assert req.exists(), "requirements.txt missing"
    lines = [l.strip() for l in req.read_text().splitlines() if l.strip() and not l.strip().startswith("#")]
    assert len(lines) > 0, "No requirements found"
    for l in lines:
        assert " " not in l, f"Requirement looks malformed: {l}"

def test_env_example_has_keys():
    env = ROOT / ".env.example"
    assert env.exists(), ".env.example missing"
    content = env.read_text()
    for key in ("OLLAMA_URL", "LLM_MODEL", "WHISPER_MODEL"):
        assert f"{key}=" in content, f"Missing key {key}"

def test_phase0_ok_print():
    print("Phase 0 setup looks good")


def test_key_modules_exist():
    files = [
        "src/input/text_processor.py",
        "src/input/audio_handler.py",
        "src/input/speaker_diarizer.py",
        "src/processing/llm_engine.py",
        "src/processing/prompt_templates.py",
        "src/processing/summarizer.py",
        "src/pipeline.py",
    ]
    for f in files:
        p = ROOT / f
        assert p.exists() and p.is_file(), f"Missing file: {p}"
