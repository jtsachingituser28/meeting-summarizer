"""
Unit Tests for Meeting Summarizer & Action Item Extractor
=========================================================
Run with: pytest tests/ -v
"""

import pytest
import os
import json
import tempfile
from pathlib import Path

from src.summarizer import MeetingSummarizer
from src.action_extractor import ActionItemExtractor
from src.report_generator import ReportGenerator


# ---- Sample Data ----

SAMPLE_TRANSCRIPT = """
John: Good morning everyone. Let's discuss the Q4 roadmap.
Sarah, can you prepare the budget report by Friday?
Sarah: Sure, I'll have it ready. We also need to follow up with the design team.
John: I'll schedule a meeting with them next week.
Action item: Mike to finalize the vendor list by Wednesday.
Mike: Understood. I'll also make sure to update the project tracker.
Lisa: Can you review the marketing plan? It's urgent and needs approval today.
John: Please send me the latest version and I'll review it this afternoon.
"""

SHORT_TRANSCRIPT = "Hello. Brief meeting."

EMPTY_TRANSCRIPT = ""


# ===================== Summarizer Tests =====================

class TestMeetingSummarizer:
    """Tests for the MeetingSummarizer class."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.summarizer = MeetingSummarizer()

    def test_summarize_returns_string(self):
        result = self.summarizer.summarize(SAMPLE_TRANSCRIPT)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_summary_shorter_than_transcript(self):
        summary = self.summarizer.summarize(SAMPLE_TRANSCRIPT, ratio=0.3)
        assert len(summary.split()) < len(SAMPLE_TRANSCRIPT.split())

    def test_summary_ratio_affects_length(self):
        short_summary = self.summarizer.summarize(SAMPLE_TRANSCRIPT, ratio=0.2)
        long_summary = self.summarizer.summarize(SAMPLE_TRANSCRIPT, ratio=0.5)
        assert len(short_summary.split()) <= len(long_summary.split())

    def test_empty_transcript(self):
        result = self.summarizer.summarize(EMPTY_TRANSCRIPT)
        assert "no content" in result.lower() or len(result) > 0

    def test_short_transcript(self):
        result = self.summarizer.summarize(SHORT_TRANSCRIPT)
        assert isinstance(result, str)

    def test_key_topics_returns_list(self):
        topics = self.summarizer.get_key_topics(SAMPLE_TRANSCRIPT)
        assert isinstance(topics, list)

    def test_key_topics_has_tuples(self):
        topics = self.summarizer.get_key_topics(SAMPLE_TRANSCRIPT, top_n=5)
        if topics:
            assert isinstance(topics[0], tuple)
            assert len(topics[0]) == 2

    def test_key_topics_respects_top_n(self):
        topics = self.summarizer.get_key_topics(SAMPLE_TRANSCRIPT, top_n=3)
        assert len(topics) <= 3


# ===================== Action Extractor Tests =====================

class TestActionItemExtractor:
    """Tests for the ActionItemExtractor class."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.extractor = ActionItemExtractor()

    def test_extract_returns_list(self):
        result = self.extractor.extract(SAMPLE_TRANSCRIPT)
        assert isinstance(result, list)

    def test_extract_finds_action_items(self):
        result = self.extractor.extract(SAMPLE_TRANSCRIPT)
        assert len(result) > 0, "Should find at least one action item"

    def test_action_item_structure(self):
        result = self.extractor.extract(SAMPLE_TRANSCRIPT)
        if result:
            item = result[0]
            assert "task" in item
            assert "assignee" in item
            assert "priority" in item
            assert "deadline" in item
            assert "context" in item

    def test_priority_values(self):
        result = self.extractor.extract(SAMPLE_TRANSCRIPT)
        valid_priorities = {"High", "Medium", "Low"}
        for item in result:
            assert item["priority"] in valid_priorities

    def test_detects_high_priority(self):
        urgent_text = "This is urgent. Please finish the report today. It's critical."
        result = self.extractor.extract(urgent_text)
        if result:
            priorities = [item["priority"] for item in result]
            assert "High" in priorities

    def test_detects_explicit_action_items(self):
        text = "Action item: Mike to finalize the vendor list by Wednesday."
        result = self.extractor.extract(text)
        assert len(result) > 0

    def test_empty_transcript_returns_empty(self):
        result = self.extractor.extract("")
        assert result == []

    def test_no_duplicates(self):
        text = (
            "Please review the report. Can you review the report. "
            "Make sure to review the report."
        )
        result = self.extractor.extract(text)
        tasks = [item["task"].lower() for item in result]
        assert len(tasks) == len(set(tasks)), "Should not have duplicate tasks"


# ===================== Report Generator Tests =====================

class TestReportGenerator:
    """Tests for the ReportGenerator class."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.generator = ReportGenerator()
        self.sample_data = {
            "meeting_date": "2026-04-01 10:00",
            "transcript": SAMPLE_TRANSCRIPT,
            "summary": "Team discussed Q4 roadmap and assigned tasks.",
            "action_items": [
                {
                    "task": "Prepare budget report",
                    "assignee": "Sarah",
                    "priority": "Medium",
                    "deadline": "Friday",
                    "context": "Sarah, can you prepare the budget report by Friday?",
                }
            ],
            "word_count": len(SAMPLE_TRANSCRIPT.split()),
            "source": "test_audio.wav",
        }

    def test_generate_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = self.generator.generate(self.sample_data, "json", tmpdir)
            assert path.endswith(".json")
            assert os.path.exists(path)

            with open(path) as f:
                data = json.load(f)
            assert "summary" in data
            assert "action_items" in data

    def test_generate_markdown(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = self.generator.generate(self.sample_data, "markdown", tmpdir)
            assert path.endswith(".md")
            assert os.path.exists(path)

            with open(path) as f:
                content = f.read()
            assert "# Meeting Summary Report" in content
            assert "Action Items" in content

    def test_generate_text(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = self.generator.generate(self.sample_data, "txt", tmpdir)
            assert path.endswith(".txt")
            assert os.path.exists(path)

    def test_invalid_format_raises_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with pytest.raises(ValueError):
                self.generator.generate(self.sample_data, "pdf", tmpdir)

    def test_creates_output_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            nested = os.path.join(tmpdir, "a", "b", "c")
            path = self.generator.generate(self.sample_data, "json", nested)
            assert os.path.exists(path)
