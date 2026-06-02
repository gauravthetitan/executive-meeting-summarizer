# Manual Web UI Test

1. Ensure Ollama is running: `ollama serve`
2. Ensure Gemma4 is pulled: `ollama pull gemma4`
3. Run the web UI: `streamlit run src/web/ui.py`
4. Open browser to http://localhost:8501
5. Test with sample transcript (paste or upload `examples/sample_meeting.txt`)
6. Verify:
   - Summary generates correctly
   - Action items table appears
   - Download buttons produce files
   - Sentiment score is displayed
7. (Optional) Test with an audio file (e.g., a short meeting recording)
