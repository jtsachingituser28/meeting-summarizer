"""
Meeting Summarizer Module
=========================
Generates concise summaries from meeting transcripts.

Uses extractive summarization with spaCy NLP:
- Scores sentences by keyword importance and position
- Selects the most relevant sentences for the summary
"""

import re
from collections import Counter

import spacy


class MeetingSummarizer:
    """Generates concise meeting summaries from transcripts."""

    def __init__(self, model: str = "en_core_web_sm"):
        """
        Initialize the summarizer.

        Args:
            model: spaCy language model to use
        """
        try:
            self.nlp = spacy.load(model)
        except OSError:
            print(f"  [INFO] Downloading spaCy model '{model}'...")
            from spacy.cli import download
            download(model)
            self.nlp = spacy.load(model)

    def summarize(self, transcript: str, ratio: float = 0.3) -> str:
        """
        Summarize a meeting transcript.

        Args:
            transcript: The full meeting transcript text
            ratio: Fraction of sentences to keep (0.0 to 1.0)

        Returns:
            Concise meeting summary
        """
        if not transcript.strip():
            return "No content to summarize."

        # Clean the transcript
        cleaned = self._clean_text(transcript)

        # Process with spaCy
        doc = self.nlp(cleaned)

        # Get sentences
        sentences = [sent.text.strip() for sent in doc.sents if len(sent.text.strip()) > 10]

        if not sentences:
            return "Transcript too short to summarize."

        # Score each sentence
        scores = self._score_sentences(sentences, doc)

        # Select top sentences (maintain original order)
        num_sentences = max(3, int(len(sentences) * ratio))
        num_sentences = min(num_sentences, len(sentences))

        # Get indices of top-scored sentences
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        selected_indices = sorted(ranked[:num_sentences])

        # Build summary
        summary_sentences = [sentences[i] for i in selected_indices]
        summary = " ".join(summary_sentences)

        return summary

    def get_key_topics(self, transcript: str, top_n: int = 10) -> list:
        """
        Extract key topics/keywords from the transcript.

        Args:
            transcript: Meeting transcript text
            top_n: Number of top keywords to return

        Returns:
            List of (keyword, frequency) tuples
        """
        doc = self.nlp(self._clean_text(transcript))

        # Extract meaningful nouns and proper nouns
        keywords = []
        for token in doc:
            if (
                token.pos_ in ("NOUN", "PROPN")
                and not token.is_stop
                and len(token.text) > 2
            ):
                keywords.append(token.lemma_.lower())

        # Count and rank
        counts = Counter(keywords)
        return counts.most_common(top_n)

    def _clean_text(self, text: str) -> str:
        """Clean transcript text for processing."""
        # Remove filler words common in meetings
        fillers = [
            r"\bum+\b", r"\buh+\b", r"\bhmm+\b", r"\blike\b",
            r"\byou know\b", r"\bbasically\b", r"\bactually\b",
            r"\bso+\b(?=\s)", r"\bright\b(?=\s*,)"
        ]
        cleaned = text
        for pattern in fillers:
            cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)

        # Normalize whitespace
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return cleaned

    def _score_sentences(self, sentences: list, doc) -> list:
        """
        Score sentences based on multiple factors:
        - Keyword frequency (TF-based)
        - Position in transcript (first/last sentences are important)
        - Length (not too short, not too long)
        - Contains named entities (people, orgs, dates)
        """
        # Build word frequency map (excluding stopwords)
        word_freq = Counter()
        for token in doc:
            if not token.is_stop and not token.is_punct and len(token.text) > 2:
                word_freq[token.text.lower()] += 1

        # Normalize frequencies
        max_freq = max(word_freq.values()) if word_freq else 1
        for word in word_freq:
            word_freq[word] /= max_freq

        # Action/decision keywords get a boost
        action_keywords = {
            "decide", "agreed", "action", "deadline", "task", "assign",
            "complete", "deliver", "review", "approve", "schedule",
            "plan", "budget", "goal", "priority", "update", "next",
            "follow", "responsible", "owner", "due", "milestone",
        }

        scores = []
        for i, sentence in enumerate(sentences):
            score = 0.0
            sent_doc = self.nlp(sentence)

            # Factor 1: Word importance
            for token in sent_doc:
                word = token.text.lower()
                score += word_freq.get(word, 0)

            # Normalize by sentence length
            word_count = len(sentence.split())
            if word_count > 0:
                score /= word_count

            # Factor 2: Position bonus (first 15% and last 15%)
            position_ratio = i / max(len(sentences) - 1, 1)
            if position_ratio < 0.15 or position_ratio > 0.85:
                score *= 1.3

            # Factor 3: Action keyword bonus
            lower_sent = sentence.lower()
            for keyword in action_keywords:
                if keyword in lower_sent:
                    score *= 1.2
                    break

            # Factor 4: Named entity bonus
            if sent_doc.ents:
                score *= 1.15

            # Factor 5: Optimal length bonus (15-40 words)
            if 15 <= word_count <= 40:
                score *= 1.1

            scores.append(score)

        return scores
