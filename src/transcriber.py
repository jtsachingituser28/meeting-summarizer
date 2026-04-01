"""
Audio Transcriber Module
========================
Converts meeting audio files to text using Google Speech Recognition API.
Supports: .wav, .mp3, .m4a, .ogg, .flac

Handles long audio by splitting into chunks for accurate transcription.
"""

import os
import tempfile
from pathlib import Path

import speech_recognition as sr
from pydub import AudioSegment
from pydub.silence import split_on_silence


class AudioTranscriber:
    """Transcribes meeting audio files into text."""

    def __init__(self, language: str = "en-US"):
        """
        Initialize the transcriber.

        Args:
            language: Language code for speech recognition (default: en-US)
        """
        self.recognizer = sr.Recognizer()
        self.language = language

        # Adjustable settings for noise and pause detection
        self.chunk_silence_thresh = -40     # dBFS threshold for silence
        self.min_silence_length = 500       # ms of silence to split on
        self.pause_padding = 300            # ms of padding around chunks

    def transcribe(self, audio_path: str) -> str:
        """
        Transcribe an audio file to text.

        Args:
            audio_path: Path to the audio file

        Returns:
            Full transcript as a string
        """
        audio_path = Path(audio_path)
        print(f"  -> Loading audio file: {audio_path.name}")

        # Load audio using pydub (handles mp3, wav, m4a, ogg, flac)
        audio = self._load_audio(audio_path)

        # Split audio into manageable chunks based on silence
        chunks = self._split_into_chunks(audio)
        print(f"  -> Split into {len(chunks)} audio chunk(s)")

        # Transcribe each chunk
        full_transcript = []
        for i, chunk in enumerate(chunks):
            print(f"  -> Transcribing chunk {i + 1}/{len(chunks)}...", end="\r")
            text = self._transcribe_chunk(chunk)
            if text:
                full_transcript.append(text)

        print()  # Clear the \r line
        return " ".join(full_transcript)

    def transcribe_from_microphone(self, duration: int = None) -> str:
        """
        Transcribe audio directly from the microphone.

        Args:
            duration: Recording duration in seconds (None = until silence)

        Returns:
            Transcript text
        """
        with sr.Microphone() as source:
            print("  -> Adjusting for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("  -> Listening... (speak now)")

            if duration:
                audio_data = self.recognizer.record(source, duration=duration)
            else:
                audio_data = self.recognizer.listen(source)

            print("  -> Processing speech...")

        try:
            text = self.recognizer.recognize_google(
                audio_data, language=self.language
            )
            return text
        except sr.UnknownValueError:
            return "[Could not understand the audio]"
        except sr.RequestError as e:
            return f"[Speech Recognition API error: {e}]"

    def _load_audio(self, audio_path: Path) -> AudioSegment:
        """Load audio file in any supported format."""
        suffix = audio_path.suffix.lower()
        format_map = {
            ".wav": "wav",
            ".mp3": "mp3",
            ".m4a": "m4a",
            ".ogg": "ogg",
            ".flac": "flac",
        }

        audio_format = format_map.get(suffix)
        if not audio_format:
            raise ValueError(f"Unsupported audio format: {suffix}")

        return AudioSegment.from_file(str(audio_path), format=audio_format)

    def _split_into_chunks(self, audio: AudioSegment) -> list:
        """
        Split audio into chunks based on silence detection.
        Falls back to fixed-length chunks if silence detection fails.
        """
        chunks = split_on_silence(
            audio,
            min_silence_len=self.min_silence_length,
            silence_thresh=self.chunk_silence_thresh,
            keep_silence=self.pause_padding,
        )

        # If no splits found, use fixed 60-second chunks
        if not chunks:
            chunk_length_ms = 60 * 1000
            chunks = [
                audio[i:i + chunk_length_ms]
                for i in range(0, len(audio), chunk_length_ms)
            ]

        return chunks

    def _transcribe_chunk(self, audio_chunk: AudioSegment) -> str:
        """Transcribe a single audio chunk using Google Speech Recognition."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
            audio_chunk.export(tmp_path, format="wav")

        try:
            with sr.AudioFile(tmp_path) as source:
                audio_data = self.recognizer.record(source)

            text = self.recognizer.recognize_google(
                audio_data, language=self.language
            )
            return text

        except sr.UnknownValueError:
            return ""  # Chunk was unintelligible
        except sr.RequestError as e:
            print(f"\n  [WARNING] API request failed: {e}")
            return ""
        finally:
            os.unlink(tmp_path)  # Clean up temp file
