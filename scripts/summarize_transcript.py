"""Generate MeetingSummary from a cleaned transcript using the local Ollama LLM.

Usage: python scripts/summarize_transcript.py [input_txt]
Defaults to data/summaries/sample-speech-1m.txt

Saves JSON to data/summaries/<stem>-summary.json
"""
import sys
from pathlib import Path
import json

in_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data" / "summaries" / "sample-speech-1m.txt"
if not in_path.exists():
    print(f"Transcript not found: {in_path}")
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.processing.llm_engine import OllamaEngine
from src.processing.summarizer import SummaryGenerator

async def run():
    txt = in_path.read_text(encoding='utf-8')
    try:
        llm = await OllamaEngine.create()
    except Exception as e:
        print(f"Could not connect to Ollama: {e}")
        print("Ensure Ollama is running at http://localhost:11434 and the model (e.g., gemma4) is installed.")
        return

    try:
        gen = SummaryGenerator(llm)
        summary = await gen.generate(txt, title=in_path.stem)
        out = {
            "title": summary.title,
            "date": summary.date,
            "duration_minutes": summary.duration_minutes,
            "attendees": summary.attendees,
            "summary_paragraph": summary.summary_paragraph,
            "key_decisions": summary.key_decisions,
            "action_items": summary.action_items,
            "topics_covered": summary.topics_covered,
            "sentiment_score": summary.sentiment_score,
            "sentiment_reason": summary.sentiment_reason,
        }
        out_file = in_path.parent / (in_path.stem + "-summary.json")
        out_file.write_text(json.dumps(out, indent=2), encoding='utf-8')
        print(f"Saved summary to {out_file}")
        print("Summary excerpt:\n", out['summary_paragraph'][:500])
    finally:
        try:
            await llm.close()
        except Exception:
            pass

if __name__ == '__main__':
    import asyncio
    asyncio.run(run())
