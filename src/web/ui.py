import streamlit as st
import asyncio
import sys
from pathlib import Path
from datetime import datetime
import tempfile
import os

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.processing.llm_engine import OllamaEngine
from src.pipeline import MeetingPipeline
from src.output.exporter import Exporter
from src.output.email_sender import EmailSender
from src.output.formatter import to_markdown, to_json, to_html

# Page configuration
st.set_page_config(
    page_title="Executive Meeting Summarizer",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
    }
    .stButton > button {
        background-color: #667eea;
        color: white;
        font-weight: bold;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        transition: all 0.3s;
    }
    .stButton > button:hover {
        background-color: #5a67d8;
        transform: translateY(-2px);
    }
    .action-item {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #667eea;
    }
    .decision {
        background-color: #e8f4f8;
        padding: 0.8rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #3498db;
    }
    .sentiment-positive {
        background-color: #d4edda;
        color: #155724;
        padding: 0.5rem;
        border-radius: 8px;
        font-weight: bold;
    }
    .sentiment-neutral {
        background-color: #fff3cd;
        color: #856404;
        padding: 0.5rem;
        border-radius: 8px;
        font-weight: bold;
    }
    .sentiment-negative {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.5rem;
        border-radius: 8px;
        font-weight: bold;
    }
    .metric-card {
        background-color: white;
        border-radius: 8px;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    hr {
        margin: 2rem 0;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'summary' not in st.session_state:
        st.session_state.summary = None
    if 'processing' not in st.session_state:
        st.session_state.processing = False
    if 'error' not in st.session_state:
        st.session_state.error = None


async def process_meeting(file_content: bytes, file_name: str, input_type: str, model: str, temperature: float):
    """Background processing of meeting"""
    # NOTE: Streamlit runs its own event loop and threading model. In this
    # implementation we create a new event loop inside the synchronous
    # Streamlit callback (`loop = asyncio.new_event_loop()`) to run async
    # functions. This is acceptable for a simple app, but for production
    # consider integrating with Streamlit's async support or using
    # `asyncio.run()` at module level to avoid event loop conflicts.
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file_name).suffix) as tmp:
            tmp.write(file_content)
            tmp_path = tmp.name
        
        # Initialize LLM engine
        llm = await OllamaEngine.create(model=model)
        
        # Create pipeline
        pipeline = MeetingPipeline(llm)
        
        # Process (override pipeline's summarizer temperature? We'll use default 0.3)
        # For custom temperature, we could modify summarizer, but keep simple for now
        summary = await pipeline.process(tmp_path, input_type=input_type)
        
        # Clean up temp file
        os.unlink(tmp_path)
        
        return summary
    except Exception as e:
        st.session_state.error = str(e)
        return None
    finally:
        await llm.close()


def main():
    st.markdown("""
    <div class="main-header">
        <h1>📝 Executive Meeting Summarizer</h1>
        <p>Transform meeting chaos into actionable insights</p>
    </div>
    """, unsafe_allow_html=True)
    
    initialize_session_state()
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        model_choice = st.selectbox(
            "LLM Model",
            ["gemma4", "llama3", "mistral", "phi3"],
            help="Choose the AI model for summarization. Gemma4 recommended."
        )
        
        temperature = st.slider(
            "Temperature (creativity)",
            min_value=0.0,
            max_value=1.0,
            value=0.3,
            step=0.05,
            help="Lower = more factual and consistent, Higher = more creative"
        )
        
        st.divider()
        
        st.header("📤 Export Options")
        export_format = st.multiselect(
            "Export formats",
            ["Markdown", "JSON", "HTML"],
            default=["Markdown"],
            help="Select which formats to save when generating summary"
        )
        
        email_recipients = st.text_input(
            "Email recipients (comma separated)",
            placeholder="john@example.com, sarah@example.com",
            help="Optional – send summary via email (requires SMTP config in .env)"
        )
        
        st.divider()
        
        st.info("💡 **Pro Tip**: Use temperature 0.2-0.4 for accurate meeting minutes. Lower values give more consistent extractions.")
        
        # Display connection status
        st.divider()
        st.header("🔌 Status")
        try:
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            if response.status_code == 200:
                st.success("✅ Ollama connected")
            else:
                st.error("❌ Ollama not responding")
        except:
            st.error("❌ Ollama not running")
    
    # Main area – two columns
    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        st.header("📂 Input")
        
        input_method = st.radio(
            "Choose input method:",
            ["📄 Paste Transcript", "📁 Upload File"],
            horizontal=True
        )
        
        transcript_text = ""
        uploaded_file = None
        
        if input_method == "📄 Paste Transcript":
            transcript_text = st.text_area(
                "Paste your meeting transcript here",
                height=400,
                placeholder="""Example:
John: Let's discuss the Q4 marketing strategy.

Sarah: I think we should focus on social media campaigns. We need to increase engagement by 20%.

John: Good idea. Sarah, can you lead this initiative? Aim for launch by December 1st.

Sarah: Yes, I'll work with the design team.

Mike: What's our budget for this?

John: We have $50,000 allocated. Mike, please prepare a budget breakdown by Friday.

Meeting ends with agreement on social media focus."""
            )
            input_type = "text"
            file_name = "pasted_transcript.txt"
            
        else:  # Upload File
            uploaded_file = st.file_uploader(
                "Upload transcript or audio file",
                type=['txt', 'md', 'mp3', 'wav', 'm4a'],
                help="Text files (.txt, .md) or audio files (.mp3, .wav, .m4a)"
            )
            if uploaded_file:
                transcript_text = uploaded_file.read().decode('utf-8') if uploaded_file.name.endswith(('.txt','.md')) else "[Audio file – will be transcribed]"
                input_type = "audio" if uploaded_file.name.endswith(('.mp3','.wav','.m4a')) else "text"
                file_name = uploaded_file.name
        
        generate_button = st.button(
            "🚀 Generate Summary",
            type="primary",
            use_container_width=True,
            disabled=st.session_state.processing
        )
        
        if st.session_state.error:
            st.error(f"❌ Error: {st.session_state.error}")
            st.session_state.error = None
    
    with col2:
        st.header("📋 Output")
        
        if generate_button:
            if input_method == "📄 Paste Transcript" and not transcript_text.strip():
                st.warning("Please enter a transcript.")
            elif input_method == "📁 Upload File" and not uploaded_file:
                st.warning("Please upload a file.")
            else:
                st.session_state.processing = True
                
                # Prepare file content
                if input_method == "📄 Paste Transcript":
                    file_content = transcript_text.encode('utf-8')
                else:
                    file_content = uploaded_file.read()
                
                with st.spinner("🤖 Analyzing meeting... This may take a moment."):
                    # Run async processing
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    summary = loop.run_until_complete(
                        process_meeting(file_content, file_name, input_type, model_choice, temperature)
                    )
                    loop.close()
                
                if summary:
                    st.session_state.summary = summary
                    st.success("✅ Summary generated successfully!")
                else:
                    st.error("Failed to generate summary. Check Ollama is running and try again.")
                
                st.session_state.processing = False
        
        # Display results if available
        if st.session_state.summary:
            summary = st.session_state.summary
            
            # Metrics row
            col_a, col_b, col_c, col_d = st.columns(4)
            with col_a:
                st.metric("Action Items", len(summary.action_items))
            with col_b:
                st.metric("Key Decisions", len(summary.key_decisions))
            with col_c:
                st.metric("Duration", f"{summary.duration_minutes} min")
            with col_d:
                sentiment_color = "positive" if summary.sentiment_score > 0.3 else "neutral" if summary.sentiment_score >= -0.3 else "negative"
                st.markdown(f'<div class="sentiment-{sentiment_color}" style="text-align:center;">Sentiment: {summary.sentiment_score:.2f}</div>', unsafe_allow_html=True)
            
            st.divider()
            
            # Tabs for different views
            tab1, tab2, tab3, tab4 = st.tabs(["📊 Summary", "✅ Action Items", "🎯 Decisions", "📚 Topics"])
            
            with tab1:
                st.markdown("### Executive Summary")
                st.write(summary.summary_paragraph)
                st.markdown(f"**Date:** {summary.date}")
                st.markdown(f"**Attendees:** {', '.join(summary.attendees) if summary.attendees else 'Not specified'}")
                st.markdown(f"**Sentiment reason:** {summary.sentiment_reason}")
            
            with tab2:
                if summary.action_items:
                    for idx, item in enumerate(summary.action_items, 1):
                        st.markdown(f"""
                        <div class="action-item">
                            <strong>✅ Task {idx}:</strong> {item.get('task', 'N/A')}<br>
                            <strong>👤 Owner:</strong> {item.get('owner', 'Unassigned')}<br>
                            <strong>📅 Deadline:</strong> {item.get('deadline', 'TBD')}
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("No action items identified.")
            
            with tab3:
                if summary.key_decisions:
                    for decision in summary.key_decisions:
                        st.markdown(f'<div class="decision">🎯 {decision}</div>', unsafe_allow_html=True)
                else:
                    st.info("No key decisions extracted.")
            
            with tab4:
                if summary.topics_covered:
                    st.markdown("### Topics Discussed")
                    for topic in summary.topics_covered:
                        st.markdown(f"- {topic}")
                else:
                    st.info("No topics extracted.")
            
            # Download buttons
            st.divider()
            st.markdown("### 💾 Export")
            
            col_dl1, col_dl2, col_dl3 = st.columns(3)
            
            exporter = Exporter(output_dir="data/summaries")
            if "Markdown" in export_format:
                with col_dl1:
                    md_content = to_markdown(summary)
                    st.download_button(
                        "📥 Download Markdown",
                        md_content,
                        file_name=f"{summary.title.replace(' ', '_')}_summary.md",
                        mime="text/markdown"
                    )
            if "JSON" in export_format:
                with col_dl2:
                    json_content = to_json(summary)
                    st.download_button(
                        "📥 Download JSON",
                        json_content,
                        file_name=f"{summary.title.replace(' ', '_')}_summary.json",
                        mime="application/json"
                    )
            if "HTML" in export_format:
                with col_dl3:
                    html_content = to_html(summary)
                    st.download_button(
                        "📥 Download HTML",
                        html_content,
                        file_name=f"{summary.title.replace(' ', '_')}_summary.html",
                        mime="text/html"
                    )
            
            # Email sending
            if email_recipients.strip():
                recipients = [r.strip() for r in email_recipients.split(",") if r.strip()]
                if st.button("✉️ Send via Email", use_container_width=True):
                    try:
                        emailer = EmailSender()
                        emailer.configure()  # reads from env
                        success = emailer.send_summary(summary, recipients)
                        if success:
                            st.success(f"Email sent to {', '.join(recipients)}")
                        else:
                            st.error("Failed to send email. Check SMTP configuration.")
                    except Exception as e:
                        st.error(f"Email error: {e}")


if __name__ == "__main__":
    main()
"""Streamlit UI — interactive frontend for the summarizer.

Phase 0: placeholder. Implementation arrives in a later phase.
"""
