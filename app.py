"""
Meeting Summarizer & Action Item Extractor
===========================================
CLI entry point for processing meeting audio files.

Usage:
    python app.py --audio <path_to_audio_file>
    python app.py --audio meeting.wav --format markdown
    python app.py --text <path_to_transcript.txt>
"""

import argparse
import sys
import json
from pathlib import Path
from datetime import datetime

from src.transcriber import AudioTranscriber
from src.summarizer import MeetingSummarizer
from src.action_extractor import ActionItemExtractor
from src.report_generator import ReportGenerator


def main():
    parser = argparse.ArgumentParser(
        description="Meeting Summarizer & Action Item Extractor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python app.py --audio meeting.wav
  python app.py --audio meeting.mp3 --format markdown
  python app.py --text transcript.txt --format json
  python app.py --audio meeting.wav --output results/
        """
    )

    # Input options (either audio or text)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--audio", type=str,
        help="Path to meeting audio file (.wav, .mp3, .m4a, .ogg, .flac)"
    )
    input_group.add_argument(
        "--text", type=str,
        help="Path to an existing transcript text file (.txt)"
    )

    # Output options
    parser.add_argument(
        "--format", type=str, choices=["json", "markdown", "txt"],
        default="markdown",
        help="Output report format (default: markdown)"
    )
    parser.add_argument(
        "--output", type=str, default="output",
        help="Output directory for reports (default: output/)"
    )

    args = parser.parse_args()

    print("=" * 60)
    print("  Meeting Summarizer & Action Item Extractor")
    print("=" * 60)

    # ---- Step 1: Get transcript ----
    if args.audio:
        audio_path = Path(args.audio)
        if not audio_path.exists():
            print(f"[ERROR] Audio file not found: {audio_path}")
            sys.exit(1)

        supported = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}
        if audio_path.suffix.lower() not in supported:
            print(f"[ERROR] Unsupported format '{audio_path.suffix}'. Use: {supported}")
            sys.exit(1)

        print(f"\n[1/4] Transcribing audio: {audio_path.name}")
        transcriber = AudioTranscriber()
        transcript = transcriber.transcribe(str(audio_path))
        print(f"  -> Transcribed {len(transcript.split())} words")

    else:
        text_path = Path(args.text)
        if not text_path.exists():
            print(f"[ERROR] Text file not found: {text_path}")
            sys.exit(1)

        print(f"\n[1/4] Loading transcript: {text_path.name}")
        with open(text_path, "r", encoding="utf-8") as f:
            transcript = f.read().strip()
        print(f"  -> Loaded {len(transcript.split())} words")

    if not transcript:
        print("[ERROR] Transcript is empty. Check your input file.")
        sys.exit(1)

    # ---- Step 2: Generate summary ----
    print("\n[2/4] Generating meeting summary...")
    summarizer = MeetingSummarizer()
    summary = summarizer.summarize(transcript)
    print(f"  -> Summary: {len(summary.split())} words")

    # ---- Step 3: Extract action items ----
    print("\n[3/4] Extracting action items & responsibilities...")
    extractor = ActionItemExtractor()
    action_items = extractor.extract(transcript)
    print(f"  -> Found {len(action_items)} action item(s)")

    for i, item in enumerate(action_items, 1):
        print(f"     [{i}] {item['task'][:60]}...")
        print(f"         Assigned to: {item['assignee']}  |  Priority: {item['priority']}")

    # ---- Step 4: Generate report ----
    print(f"\n[4/4] Generating {args.format.upper()} report...")
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    report_data = {
        "meeting_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "transcript": transcript,
        "summary": summary,
        "action_items": action_items,
        "word_count": len(transcript.split()),
        "source": args.audio if args.audio else args.text,
    }

    generator = ReportGenerator()
    output_file = generator.generate(report_data, args.format, str(output_dir))

    print(f"\n{'=' * 60}")
    print(f"  Report saved: {output_file}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
