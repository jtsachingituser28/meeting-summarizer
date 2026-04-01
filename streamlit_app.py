"""
Streamlit Web Interface
=======================
A user-friendly web app for the Meeting Summarizer tool.

Run with:
    streamlit run streamlit_app.py
"""

import streamlit as st
import tempfile
import os
from pathlib import Path

from src.transcriber import AudioTranscriber
from src.summarizer import MeetingSummarizer
from src.action_extractor import ActionItemExtractor
from src.report_generator import ReportGenerator


# ---- Page Configuration ----
st.set_page_config(
    page_title="Meeting Summarizer",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---- Custom CSS ----
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #6c757d;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .action-high { border-left: 4px solid #e74c3c; padding-left: 12px; }
    .action-medium { border-left: 4px solid #f39c12; padding-left: 12px; }
    .action-low { border-left: 4px solid #27ae60; padding-left: 12px; }
</style>
""", unsafe_allow_html=True)


def main():
    # ---- Sidebar ----
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/meeting.png", width=64)
        st.title("Settings")

        input_method = st.radio(
            "Input Method",
            ["Upload Audio File", "Paste Transcript Text"],
            index=0,
        )

        output_format = st.selectbox(
            "Report Format",
            ["markdown", "json", "txt"],
            index=0,
        )

        summary_ratio = st.slider(
            "Summary Detail Level",
            min_value=0.1, max_value=0.6, value=0.3, step=0.05,
            help="Higher = more detailed summary"
        )

        st.divider()
        st.markdown("### About")
        st.markdown(
            "This tool converts meeting audio into text, generates "
            "concise summaries, and extracts action items with "
            "assigned responsibilities."
        )

    # ---- Main Content ----
    st.markdown('<div class="main-header">📝 Meeting Summarizer & Action Item Extractor</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Upload meeting audio or paste a transcript to get an instant summary with action items.</div>',
        unsafe_allow_html=True,
    )

    transcript = None

    # ---- Input Section ----
    if input_method == "Upload Audio File":
        uploaded_file = st.file_uploader(
            "Upload Meeting Audio",
            type=["wav", "mp3", "m4a", "ogg", "flac"],
            help="Supported formats: WAV, MP3, M4A, OGG, FLAC",
        )

        if uploaded_file:
            st.audio(uploaded_file, format=f"audio/{uploaded_file.name.split('.')[-1]}")

            if st.button("🎯 Transcribe & Analyze", type="primary", use_container_width=True):
                # Save uploaded file to a temp location
                with tempfile.NamedTemporaryFile(
                    delete=False, suffix=Path(uploaded_file.name).suffix
                ) as tmp:
                    tmp.write(uploaded_file.getbuffer())
                    tmp_path = tmp.name

                try:
                    with st.spinner("🎤 Transcribing audio..."):
                        transcriber = AudioTranscriber()
                        transcript = transcriber.transcribe(tmp_path)
                        st.session_state["transcript"] = transcript
                finally:
                    try:
                        os.unlink(tmp_path)
                    except PermissionError:
                        pass

    else:
        transcript_input = st.text_area(
            "Paste Meeting Transcript",
            height=250,
            placeholder="Paste your meeting transcript here...\n\nExample:\n"
            "John: Let's discuss the Q4 roadmap. Sarah, can you prepare the budget report by Friday?\n"
            "Sarah: Sure, I'll have it ready. We also need to follow up with the design team.\n"
            "John: I'll schedule a meeting with them next week. Action item: Mike to finalize the vendor list.",
        )

        if transcript_input and st.button("🎯 Analyze Transcript", type="primary", use_container_width=True):
            transcript = transcript_input
            st.session_state["transcript"] = transcript

    # ---- Use session state transcript ----
    if transcript is None and "transcript" in st.session_state:
        transcript = st.session_state["transcript"]

    # ---- Processing & Results ----
    if transcript:
        st.divider()

        # Generate summary
        with st.spinner("🧠 Generating summary..."):
            summarizer = MeetingSummarizer()
            summary = summarizer.summarize(transcript, ratio=summary_ratio)
            key_topics = summarizer.get_key_topics(transcript, top_n=8)

        # Extract action items
        with st.spinner("📋 Extracting action items..."):
            extractor = ActionItemExtractor()
            action_items = extractor.extract(transcript)

        # ---- Metrics Row ----
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Words", len(transcript.split()))
        with col2:
            st.metric("Summary Words", len(summary.split()))
        with col3:
            st.metric("Action Items", len(action_items))
        with col4:
            high_count = sum(1 for a in action_items if a["priority"] == "High")
            st.metric("High Priority", high_count)

        st.divider()

        # ---- Tabs ----
        tab1, tab2, tab3, tab4 = st.tabs([
            "📄 Summary", "✅ Action Items", "🔑 Key Topics", "📜 Full Transcript"
        ])

        with tab1:
            st.subheader("Meeting Summary")
            st.write(summary)

        with tab2:
            st.subheader("Action Items")

            if action_items:
                for i, item in enumerate(action_items, 1):
                    priority = item["priority"]
                    css_class = f"action-{priority.lower()}"
                    icon = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(priority, "⚪")

                    with st.container():
                        st.markdown(
                            f'<div class="{css_class}">'
                            f"<strong>{icon} {item['task']}</strong><br>"
                            f"👤 {item['assignee']} &nbsp;&nbsp;|&nbsp;&nbsp; "
                            f"⏰ {item['deadline']} &nbsp;&nbsp;|&nbsp;&nbsp; "
                            f"Priority: {priority}"
                            f"</div>",
                            unsafe_allow_html=True,
                        )
                        st.caption(f"Context: {item.get('context', '')[:120]}")
                        st.write("")
            else:
                st.info("No action items detected in this transcript.")

        with tab3:
            st.subheader("Key Topics Discussed")
            if key_topics:
                for topic, count in key_topics:
                    st.write(f"**{topic.title()}** — mentioned {count} time(s)")
            else:
                st.info("No significant topics detected.")

        with tab4:
            st.subheader("Full Transcript")
            st.text_area("Transcript", transcript, height=400, disabled=True)

        # ---- Download Report ----
        st.divider()
        st.subheader("📥 Download Report")

        from datetime import datetime
        report_data = {
            "meeting_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "transcript": transcript,
            "summary": summary,
            "action_items": action_items,
            "word_count": len(transcript.split()),
            "source": "Streamlit Upload",
        }

        generator = ReportGenerator()
        with tempfile.TemporaryDirectory() as tmpdir:
            report_path = generator.generate(report_data, output_format, tmpdir)
            with open(report_path, "r") as f:
                report_content = f.read()

            ext_map = {"json": "json", "markdown": "md", "txt": "txt"}
            mime_map = {"json": "application/json", "markdown": "text/markdown", "txt": "text/plain"}

            st.download_button(
                label=f"⬇️ Download {output_format.upper()} Report",
                data=report_content,
                file_name=f"meeting_report.{ext_map[output_format]}",
                mime=mime_map[output_format],
                use_container_width=True,
            )


if __name__ == "__main__":
    main()
