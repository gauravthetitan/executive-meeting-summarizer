#!/bin/bash
echo "Starting Executive Meeting Summarizer Web UI..."
streamlit run src/web/ui.py --server.port 8501 --server.address localhost