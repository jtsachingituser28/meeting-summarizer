"""
Report Generator Module
=======================
Generates formatted reports from processed meeting data.
Supports: JSON, Markdown, and Plain Text formats.
"""

import json
from pathlib import Path
from datetime import datetime


class ReportGenerator:
    """Generates meeting reports in various formats."""

    def generate(self, data: dict, format: str, output_dir: str) -> str:
        """
        Generate a report from meeting data.

        Args:
            data: Dict with keys: meeting_date, transcript, summary,
                  action_items, word_count, source
            format: Output format ('json', 'markdown', 'txt')
            output_dir: Directory to save the report

        Returns:
            Path to the generated report file
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if format == "json":
            return self._generate_json(data, output_dir, timestamp)
        elif format == "markdown":
            return self._generate_markdown(data, output_dir, timestamp)
        elif format == "txt":
            return self._generate_text(data, output_dir, timestamp)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _generate_json(self, data: dict, output_dir: Path, timestamp: str) -> str:
        """Generate a JSON report."""
        filename = f"meeting_report_{timestamp}.json"
        filepath = output_dir / filename

        report = {
            "report_generated": datetime.now().isoformat(),
            "meeting_date": data["meeting_date"],
            "source_file": str(data.get("source", "unknown")),
            "statistics": {
                "total_words": data["word_count"],
                "action_items_count": len(data["action_items"]),
            },
            "summary": data["summary"],
            "action_items": data["action_items"],
            "full_transcript": data["transcript"],
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        return str(filepath)

    def _generate_markdown(self, data: dict, output_dir: Path, timestamp: str) -> str:
        """Generate a Markdown report."""
        filename = f"meeting_report_{timestamp}.md"
        filepath = output_dir / filename

        lines = []
        lines.append(f"# Meeting Summary Report")
        lines.append(f"")
        lines.append(f"**Date:** {data['meeting_date']}")
        lines.append(f"**Source:** `{data.get('source', 'N/A')}`")
        lines.append(f"**Word Count:** {data['word_count']}")
        lines.append(f"")
        lines.append(f"---")
        lines.append(f"")

        # Summary section
        lines.append(f"## Summary")
        lines.append(f"")
        lines.append(data["summary"])
        lines.append(f"")
        lines.append(f"---")
        lines.append(f"")

        # Action Items section
        lines.append(f"## Action Items ({len(data['action_items'])})")
        lines.append(f"")

        if data["action_items"]:
            lines.append(f"| # | Task | Assignee | Priority | Deadline |")
            lines.append(f"|---|------|----------|----------|----------|")

            for i, item in enumerate(data["action_items"], 1):
                task = item["task"][:80]
                assignee = item["assignee"]
                priority = item["priority"]
                deadline = item["deadline"]

                # Priority emoji
                priority_icon = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(priority, "⚪")

                lines.append(
                    f"| {i} | {task} | {assignee} | {priority_icon} {priority} | {deadline} |"
                )

            lines.append(f"")

            # Detailed action items
            lines.append(f"### Detailed Action Items")
            lines.append(f"")

            for i, item in enumerate(data["action_items"], 1):
                lines.append(f"**{i}. {item['task']}**")
                lines.append(f"")
                lines.append(f"- **Assigned to:** {item['assignee']}")
                lines.append(f"- **Priority:** {item['priority']}")
                lines.append(f"- **Deadline:** {item['deadline']}")
                lines.append(f"- **Context:** _{item.get('context', 'N/A')}_")
                lines.append(f"")
        else:
            lines.append(f"_No action items detected._")
            lines.append(f"")

        lines.append(f"---")
        lines.append(f"")

        # Transcript section
        lines.append(f"## Full Transcript")
        lines.append(f"")
        lines.append(f"<details>")
        lines.append(f"<summary>Click to expand transcript</summary>")
        lines.append(f"")
        lines.append(data["transcript"])
        lines.append(f"")
        lines.append(f"</details>")
        lines.append(f"")

        # Footer
        lines.append(f"---")
        lines.append(
            f"_Report generated by Meeting Summarizer & Action Item Extractor on "
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_"
        )

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return str(filepath)

    def _generate_text(self, data: dict, output_dir: Path, timestamp: str) -> str:
        """Generate a plain text report."""
        filename = f"meeting_report_{timestamp}.txt"
        filepath = output_dir / filename

        lines = []
        lines.append("=" * 60)
        lines.append("  MEETING SUMMARY REPORT")
        lines.append("=" * 60)
        lines.append(f"Date:       {data['meeting_date']}")
        lines.append(f"Source:     {data.get('source', 'N/A')}")
        lines.append(f"Word Count: {data['word_count']}")
        lines.append("")

        lines.append("-" * 60)
        lines.append("SUMMARY")
        lines.append("-" * 60)
        lines.append(data["summary"])
        lines.append("")

        lines.append("-" * 60)
        lines.append(f"ACTION ITEMS ({len(data['action_items'])})")
        lines.append("-" * 60)

        if data["action_items"]:
            for i, item in enumerate(data["action_items"], 1):
                lines.append(f"  [{i}] {item['task']}")
                lines.append(f"      Assignee: {item['assignee']}")
                lines.append(f"      Priority: {item['priority']}")
                lines.append(f"      Deadline: {item['deadline']}")
                lines.append("")
        else:
            lines.append("  No action items detected.")
            lines.append("")

        lines.append("-" * 60)
        lines.append("FULL TRANSCRIPT")
        lines.append("-" * 60)
        lines.append(data["transcript"])
        lines.append("")

        lines.append("=" * 60)
        lines.append(
            f"Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return str(filepath)
