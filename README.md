# 📝 Meeting Summarizer & Action Item Extractor

> **A Python-based tool that converts meeting audio into text, generates concise summaries, and extracts action items with assigned responsibilities.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20UI-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![spaCy](https://img.shields.io/badge/spaCy-NLP-09A3D5?logo=spacy&logoColor=white)](https://spacy.io)
[![CI](https://github.com/jtsachingituser28/meeting-summarizer/actions/workflows/ci.yml/badge.svg)](https://github.com/jtsachingituser28/meeting-summarizer/actions)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 🎯 Overview

Meetings are essential for collaboration, but manually documenting them is time-consuming and error-prone. This tool automates the entire post-meeting workflow:

1. **Audio → Text**: Converts meeting audio recordings (WAV, MP3, M4A, OGG, FLAC) into text transcripts using Google Speech Recognition.
2. **Text → Summary**: Generates a concise extractive summary using NLP-based sentence scoring with spaCy.
3. **Text → Action Items**: Automatically detects action items, identifies responsible individuals, classifies priority levels, and extracts deadlines.
4. **Report Generation**: Outputs structured reports in Markdown, JSON, or plain text formats.

**What this demonstrates:** Ability to work with real-world data, NLP processing, and automation thinking.

---

## 🏗️ Architecture

```
meeting-summarizer/
├── app.py                  # CLI entry point
├── streamlit_app.py        # Streamlit web interface
├── requirements.txt        # Python dependencies
├── setup.py                # Package setup
├── Makefile                # Dev commands (make run, make test, make web)
├── Dockerfile              # Container deployment
├── docker-compose.yml      # One-command Docker setup
├── .gitignore
├── .dockerignore
├── LICENSE                 # MIT License
├── src/
│   ├── __init__.py
│   ├── config.py           # Centralized configuration
│   ├── transcriber.py      # Audio-to-text (SpeechRecognition + pydub)
│   ├── summarizer.py       # Extractive summarization (spaCy NLP)
│   ├── action_extractor.py # Action item detection (Regex + NER)
│   └── report_generator.py # Report output (JSON / Markdown / TXT)
├── tests/
│   ├── __init__.py
│   └── test_all.py         # Unit tests (pytest)
├── sample/
│   └── sample_transcript.txt  # Sample transcript for testing
└── output/                 # Generated reports (gitignored)
```

### Pipeline Flow

```
Audio File (.wav/.mp3)          Transcript (.txt)
        │                              │
        ▼                              │
┌───────────────┐                      │
│  Transcriber  │──── Google SR ───────┤
│  (pydub +     │                      │
│  SpeechRecog) │                      │
└───────────────┘                      │
                                       ▼
                              ┌─────────────────┐
                              │   Summarizer     │
                              │   (spaCy NLP)    │
                              │                  │
                              │ • Sentence score │
                              │ • Keyword weight │
                              │ • Position bias  │
                              └────────┬─────────┘
                                       │
                              ┌────────▼─────────┐
                              │ Action Extractor  │
                              │ (Regex + NER)     │
                              │                   │
                              │ • Pattern match   │
                              │ • Assignee detect │
                              │ • Priority class  │
                              │ • Deadline parse  │
                              └────────┬──────────┘
                                       │
                              ┌────────▼─────────┐
                              │ Report Generator  │
                              │                   │
                              │ • Markdown (.md)  │
                              │ • JSON (.json)    │
                              │ • Plain Text      │
                              └───────────────────┘
```

---

## ⚙️ Tech Stack

| Component           | Technology                 | Purpose                                |
|---------------------|----------------------------|----------------------------------------|
| Language            | Python 3.8+               | Core application language              |
| Audio Transcription | SpeechRecognition + pydub  | Convert audio to text via Google SR    |
| NLP Engine          | spaCy (en_core_web_sm)     | Tokenization, NER, sentence splitting  |
| Summarization       | Custom extractive method   | Score-based sentence selection         |
| Action Detection    | Regex + spaCy NER          | Pattern matching + named entity recognition |
| Web Interface       | Streamlit                  | Interactive browser-based UI           |
| Audio Backend       | FFmpeg                     | Audio format conversion (pydub dependency) |
| Testing             | Pytest                     | Unit testing framework                 |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- FFmpeg (for audio processing)
- Internet connection (for Google Speech Recognition API)

### 1. Clone the Repository

```bash
git clone https://github.com/jtsachingituser28/meeting-summarizer.git
cd meeting-summarizer
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Activate
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg

```bash
# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows (using Chocolatey)
choco install ffmpeg
```

### 5. Download spaCy Language Model

```bash
python -m spacy download en_core_web_sm
```

---

## 📖 Usage

### Option A: Command Line Interface (CLI)

**Process an audio file:**
```bash
python app.py --audio path/to/meeting.wav
```

**Process an audio file with custom output:**
```bash
python app.py --audio meeting.mp3 --format json --output results/
```

**Process an existing transcript:**
```bash
python app.py --text sample/sample_transcript.txt --format markdown
```

**All CLI options:**
```bash
python app.py --help
```

```
usage: app.py [-h] (--audio AUDIO | --text TEXT) [--format {json,markdown,txt}] [--output OUTPUT]

Meeting Summarizer & Action Item Extractor

options:
  --audio AUDIO    Path to meeting audio file (.wav, .mp3, .m4a, .ogg, .flac)
  --text TEXT       Path to an existing transcript text file (.txt)
  --format FORMAT   Output report format: json, markdown, txt (default: markdown)
  --output OUTPUT   Output directory for reports (default: output/)
```

### Option B: Streamlit Web Interface

```bash
streamlit run streamlit_app.py
```

This opens a browser-based UI where you can:
- Upload audio files or paste transcript text
- Adjust summary detail level with a slider
- View summary, action items, and key topics in organized tabs
- Download reports in your preferred format

---

## 📋 Sample Output

### Action Items Extracted

Using the provided `sample/sample_transcript.txt`:

| #  | Task                              | Assignee | Priority | Deadline    |
|----|-----------------------------------|----------|----------|-------------|
| 1  | Finalize the vendor list          | Mike     | 🟡 Medium | Wednesday   |
| 2  | Prepare the budget report         | Sarah    | 🟡 Medium | Friday      |
| 3  | Handle demo presentation slides   | Lisa     | 🟢 Low    | Not specified |
| 4  | Coordinate with QA team           | Mike     | 🔴 High   | Thursday    |
| 5  | Start API integration work        | Sarah    | 🟢 Low    | Thursday    |

### Key Topics Detected

`roadmap`, `report`, `API`, `endpoints`, `demo`, `testing`, `QA`, `budget`

---

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pip install pytest-cov
pytest tests/ -v --cov=src --cov-report=term-missing
```

### Test Coverage

| Module             | What's Tested                                            |
|--------------------|----------------------------------------------------------|
| `summarizer.py`    | Output type, length ratio, empty input, key topics       |
| `action_extractor.py` | Detection accuracy, priority classification, deduplication |
| `report_generator.py` | JSON/MD/TXT generation, file creation, error handling   |

---

## 🔍 How It Works

### 1. Audio Transcription (`transcriber.py`)

- Loads audio files using **pydub** (supports WAV, MP3, M4A, OGG, FLAC)
- Splits long recordings into chunks based on silence detection
- Transcribes each chunk using **Google Speech Recognition API**
- Joins all chunks into a complete transcript

### 2. Extractive Summarization (`summarizer.py`)

The summarizer scores each sentence based on multiple factors:

- **Keyword frequency (TF-based):** Words that appear often are more important
- **Position bias:** First and last 15% of sentences get a 1.3x boost
- **Action keywords:** Sentences with words like "decide", "deadline", "assign" get a 1.2x boost
- **Named entities:** Sentences mentioning people/organizations get a 1.15x boost
- **Optimal length:** Sentences between 15–40 words get a 1.1x boost

It also removes common filler words ("um", "uh", "you know", "basically") before processing.

### 3. Action Item Extraction (`action_extractor.py`)

Uses a two-layer approach:

**Layer 1 — Regex Pattern Matching:** Detects 11+ action patterns including:
- Direct assignments: *"John will prepare the report"*
- Requests: *"Please review the budget"* / *"Can you follow up"*
- Decisions: *"Let's schedule a follow-up"*
- Explicit markers: *"Action item: Mike to finalize the list"*
- Deadline phrases: *"Submit by Friday"*

**Layer 2 — spaCy NER:** Identifies person names for assignee detection and extracts deadline-related entities.

**Priority Classification:**
- 🔴 **High**: "urgent", "asap", "critical", "today", "blocker"
- 🟡 **Medium**: "important", "this week", "by friday", "follow up"
- 🟢 **Low**: Everything else

### 4. Report Generation (`report_generator.py`)

Generates reports in three formats:
- **Markdown**: Structured with tables, collapsible transcript, priority icons
- **JSON**: Machine-readable format for integration with other tools
- **Plain Text**: Simple, portable format

---

## 🔧 Configuration & Customization

All settings are centralized in `src/config.py` — no need to dig through multiple files.

### Transcription Settings

```python
# src/config.py
CHUNK_SILENCE_THRESH = -40        # dBFS (lower = more sensitive to silence)
MIN_SILENCE_LENGTH = 500          # ms of silence to trigger split
PAUSE_PADDING = 300               # ms of padding around chunks
SPEECH_LANGUAGE = "en-US"         # Change for other languages
```

### Summary Length

Control the summary detail via the `ratio` parameter:

```python
summarizer = MeetingSummarizer()
summary = summarizer.summarize(transcript, ratio=0.3)  # 30% of sentences
```

### Custom Action Patterns

Add your own regex patterns in `src/action_extractor.py`:

```python
self.action_patterns.append(r"your_custom_pattern_here")
```

---

## 🐳 Docker Deployment

**Build and run with Docker Compose (recommended):**
```bash
docker-compose up --build
# App opens at http://localhost:8501
```

**Or build manually:**
```bash
docker build -t meeting-summarizer .
docker run -p 8501:8501 meeting-summarizer
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [SpeechRecognition](https://pypi.org/project/SpeechRecognition/) — Audio-to-text engine
- [pydub](https://github.com/jiaaro/pydub) — Audio file handling
- [spaCy](https://spacy.io/) — Industrial-strength NLP
- [Streamlit](https://streamlit.io/) — Web application framework

---

**Built with Python** 🐍 **| Automate your meeting notes!**
