import pytest
pytest.skip("Manual connectivity script; run directly (not for pytest).", allow_module_level=True)

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.processing.llm_engine import OllamaEngine
from src.processing.summarizer import SummaryGenerator


async def test_llm_connection():
    print("Testing Ollama connection...")
    try:
        llm = await OllamaEngine.create(model="gemma4")
        print("✓ Connected to Ollama")
        
        # Test simple generation
        response = await llm.generate("Say 'Hello, meeting summarizer ready!'")
        print(f"✓ Generation test: {response[:100]}...")
        
        await llm.close()
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


async def test_summarizer():
    print("\nTesting summarizer with sample transcript...")
    llm = await OllamaEngine.create()
    summarizer = SummaryGenerator(llm)
    
    sample = """John: Let's decide on the Q4 budget. I propose we allocate $50k to marketing.
    Sarah: Agreed. I'll take responsibility for the campaign launch by November 1st.
    John: Great. Mike, please prepare a risk assessment by Friday."""
    
    summary = await summarizer.generate(sample, title="Budget Meeting")
    print(f"✓ Summary generated: {summary.summary_paragraph[:100]}...")
    print(f"✓ Action items: {len(summary.action_items)}")
    await llm.close()
    return True


if __name__ == "__main__":
    success = asyncio.run(test_llm_connection())
    if success:
        asyncio.run(test_summarizer())
