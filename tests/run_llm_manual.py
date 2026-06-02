#!/usr/bin/env python3
"""Manual runner for LLM integration checks (safe to run directly)."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.processing.llm_engine import OllamaEngine
from src.processing.summarizer import SummaryGenerator


async def run_all():
    print("Testing Ollama connection...")
    try:
        llm = await OllamaEngine.create(model="gemma4")
        print("✓ Connected to Ollama")
        resp = await llm.generate("Say 'Hello, meeting summarizer ready!'")
        print(f"✓ Generation: {resp[:200]!r}")
        await llm.close()
    except Exception as e:
        print(f"✗ Ollama connection/generation failed: {e}")
        return

    print("\nTesting summarizer with sample transcript...")
    llm = None
    try:
        llm = await OllamaEngine.create()
        summarizer = SummaryGenerator(llm)
        sample = (
            "John: Let's decide on the Q4 budget. I propose we allocate $50k to marketing.\n"
            "Sarah: Agreed. I'll take responsibility for the campaign launch by November 1st.\n"
            "John: Great. Mike, please prepare a risk assessment by Friday."
        )
        summary = await summarizer.generate(sample, title="Budget Meeting")
        print(f"✓ Summary paragraph: {summary.summary_paragraph!r}")
        print(f"✓ Action items: {summary.action_items!r}")
    except Exception as e:
        import traceback
        print(f"✗ Summarizer test failed: {e}")
        traceback.print_exc()
    finally:
        if llm:
            try:
                await llm.close()
            except Exception:
                pass


if __name__ == "__main__":
    asyncio.run(run_all())
