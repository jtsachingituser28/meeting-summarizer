"""
Action Item Extractor Module
=============================
Extracts action items, tasks, and responsibilities from meeting transcripts.

Uses a combination of:
- Regex pattern matching for common action phrases
- spaCy NLP for named entity recognition (person detection)
- Keyword-based priority classification
"""

import re
from datetime import datetime

import spacy


class ActionItemExtractor:
    """Extracts action items and assigned responsibilities from transcripts."""

    def __init__(self, model: str = "en_core_web_sm"):
        """
        Initialize the extractor.

        Args:
            model: spaCy language model to use
        """
        try:
            self.nlp = spacy.load(model)
        except OSError:
            from spacy.cli import download
            download(model)
            self.nlp = spacy.load(model)

        # Patterns that signal an action item
        self.action_patterns = [
            # Direct assignments: "John will prepare the report"
            r"(\b[A-Z][a-z]+\b)\s+(?:will|shall|should|needs? to|has to|must)\s+(.+?)(?:\.|$)",

            # "I'll / We'll" patterns: "I'll send the docs by Friday"
            r"(?:I'?ll|we'?ll|I will|we will)\s+(.+?)(?:\.|$)",

            # "Please" requests: "Please review the budget"
            r"[Pp]lease\s+(.+?)(?:\.|$)",

            # "Can you" requests: "Can you follow up with the client"
            r"[Cc]an you\s+(.+?)(?:\.|$)",

            # "Let's" decisions: "Let's schedule a follow-up"
            r"[Ll]et'?s\s+(.+?)(?:\.|$)",

            # "Need to" patterns: "We need to finalize the proposal"
            r"(?:[Ww]e|[Yy]ou|[Tt]hey)\s+need\s+to\s+(.+?)(?:\.|$)",

            # "Make sure" patterns: "Make sure to update the tracker"
            r"[Mm]ake sure\s+(?:to\s+)?(.+?)(?:\.|$)",

            # "Action item" explicit: "Action item: review the contract"
            r"[Aa]ction\s+item[s]?\s*[:;-]\s*(.+?)(?:\.|$)",

            # "TODO" patterns: "TODO: prepare slides for Monday"
            r"[Tt][Oo][Dd][Oo]\s*[:;-]\s*(.+?)(?:\.|$)",

            # "Follow up" patterns: "Follow up on the vendor quote"
            r"[Ff]ollow[\s-]?up\s+(?:on\s+|with\s+)?(.+?)(?:\.|$)",

            # Deadline patterns: "Submit the report by Friday"
            r"(\b\w+\s+the\s+\w+)\s+by\s+(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|tomorrow|next week|end of (?:day|week|month))",
        ]

        # Keywords to classify priority
        self.high_priority_keywords = {
            "urgent", "asap", "immediately", "critical", "blocker",
            "today", "right away", "top priority", "deadline",
        }
        self.medium_priority_keywords = {
            "important", "soon", "this week", "by friday",
            "follow up", "review", "before next",
        }

    def extract(self, transcript: str) -> list:
        """
        Extract action items from a meeting transcript.

        Args:
            transcript: Full meeting transcript text

        Returns:
            List of action item dicts with keys:
            - task: Description of the action item
            - assignee: Person responsible (or 'Unassigned')
            - priority: 'High', 'Medium', or 'Low'
            - deadline: Detected deadline (or 'Not specified')
            - context: The original sentence containing the action
        """
        doc = self.nlp(transcript)
        sentences = [sent.text.strip() for sent in doc.sents]

        # Collect names mentioned in the transcript (for assignee matching)
        known_names = self._extract_person_names(doc)

        action_items = []
        seen_tasks = set()  # Avoid duplicates

        for sentence in sentences:
            for pattern in self.action_patterns:
                matches = re.finditer(pattern, sentence)
                for match in matches:
                    # Get the task description from the match
                    task = self._extract_task(match)
                    if not task or len(task.split()) < 3:
                        continue

                    # Deduplicate
                    task_key = task.lower().strip()
                    if task_key in seen_tasks:
                        continue
                    seen_tasks.add(task_key)

                    # Find who is responsible
                    assignee = self._find_assignee(match, sentence, known_names)

                    # Detect priority
                    priority = self._classify_priority(sentence)

                    # Detect deadline
                    deadline = self._find_deadline(sentence)

                    action_items.append({
                        "task": self._clean_task(task),
                        "assignee": assignee,
                        "priority": priority,
                        "deadline": deadline,
                        "context": sentence.strip(),
                    })

        # Sort by priority (High first)
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        action_items.sort(key=lambda x: priority_order.get(x["priority"], 3))

        return action_items

    def _extract_person_names(self, doc) -> set:
        """Extract all person names from the transcript using NER."""
        names = set()
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                names.add(ent.text)
        return names

    def _extract_task(self, match) -> str:
        """Extract the task description from a regex match."""
        groups = match.groups()
        if len(groups) >= 2:
            return groups[-1]  # Usually the last group is the task
        elif len(groups) == 1:
            return groups[0]
        return ""

    def _find_assignee(self, match, sentence: str, known_names: set) -> str:
        """Determine who is assigned to the action item."""
        groups = match.groups()

        # Check if the first captured group is a name
        if groups:
            potential_name = groups[0].strip()
            if potential_name in known_names:
                return potential_name

        # Search the sentence for known names
        sent_doc = self.nlp(sentence)
        for ent in sent_doc.ents:
            if ent.label_ == "PERSON":
                return ent.text

        # Check for pronoun context
        lower = sentence.lower()
        if any(p in lower for p in ["i'll", "i will", "my task"]):
            return "Speaker"

        return "Unassigned"

    def _classify_priority(self, sentence: str) -> str:
        """Classify the priority based on keywords in the sentence."""
        lower = sentence.lower()

        for keyword in self.high_priority_keywords:
            if keyword in lower:
                return "High"

        for keyword in self.medium_priority_keywords:
            if keyword in lower:
                return "Medium"

        return "Low"

    def _find_deadline(self, sentence: str) -> str:
        """Extract deadline information from the sentence."""
        deadline_patterns = [
            r"by\s+(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)",
            r"by\s+(tomorrow|end of (?:day|week|month|quarter))",
            r"by\s+(\w+\s+\d{1,2}(?:st|nd|rd|th)?)",
            r"before\s+(Monday|Tuesday|Wednesday|Thursday|Friday|next week)",
            r"due\s+(?:on\s+|by\s+)?(\w+\s*\d{0,2}(?:st|nd|rd|th)?)",
            r"deadline[:\s]+(.+?)(?:\.|$)",
            r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        ]

        for pattern in deadline_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return "Not specified"

    def _clean_task(self, task: str) -> str:
        """Clean up the extracted task description."""
        # Remove leading conjunctions and articles
        task = re.sub(r"^(and|but|or|the|a|an|to)\s+", "", task, flags=re.IGNORECASE)
        # Capitalize first letter
        task = task.strip()
        if task:
            task = task[0].upper() + task[1:]
        return task
