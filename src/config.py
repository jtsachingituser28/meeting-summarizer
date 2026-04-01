"""
Configuration Module
====================
Centralized configuration for the Meeting Summarizer application.
Modify these settings to customize behavior without touching core code.
"""

import os
from pathlib import Path


# ---- Paths ----
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
SAMPLE_DIR = BASE_DIR / "sample"

# ---- Audio Settings ----
SUPPORTED_AUDIO_FORMATS = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}
CHUNK_SILENCE_THRESH = -40        # dBFS threshold for silence detection
MIN_SILENCE_LENGTH = 500          # ms of silence to trigger split
PAUSE_PADDING = 300               # ms of padding around chunks
MAX_AUDIO_DURATION_MIN = 120      # Max audio duration in minutes

# ---- Transcription ----
SPEECH_LANGUAGE = "en-US"         # Language for Google Speech Recognition
FALLBACK_CHUNK_LENGTH_SEC = 60    # Fixed chunk size if silence split fails

# ---- Summarization ----
SPACY_MODEL = "en_core_web_sm"
DEFAULT_SUMMARY_RATIO = 0.3       # 30% of sentences kept
MIN_SUMMARY_SENTENCES = 3         # Minimum sentences in summary
MIN_SENTENCE_LENGTH = 10          # Minimum chars for a valid sentence

# Scoring weights
POSITION_BOOST = 1.3              # Boost for first/last 15% of sentences
ACTION_KEYWORD_BOOST = 1.2        # Boost for action-related sentences
ENTITY_BOOST = 1.15               # Boost for sentences with named entities
OPTIMAL_LENGTH_BOOST = 1.1        # Boost for sentences with 15-40 words

# Filler words to remove before processing
FILLER_WORDS = [
    r"\bum+\b", r"\buh+\b", r"\bhmm+\b", r"\blike\b",
    r"\byou know\b", r"\bbasically\b", r"\bactually\b",
    r"\bso+\b(?=\s)", r"\bright\b(?=\s*,)"
]

# ---- Action Item Extraction ----
HIGH_PRIORITY_KEYWORDS = {
    "urgent", "asap", "immediately", "critical", "blocker",
    "today", "right away", "top priority", "deadline",
}

MEDIUM_PRIORITY_KEYWORDS = {
    "important", "soon", "this week", "by friday",
    "follow up", "review", "before next",
}

ACTION_KEYWORDS = {
    "decide", "agreed", "action", "deadline", "task", "assign",
    "complete", "deliver", "review", "approve", "schedule",
    "plan", "budget", "goal", "priority", "update", "next",
    "follow", "responsible", "owner", "due", "milestone",
}

# ---- Report Settings ----
DEFAULT_REPORT_FORMAT = "markdown"
REPORT_FORMATS = {"json", "markdown", "txt"}

# ---- Logging ----
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
