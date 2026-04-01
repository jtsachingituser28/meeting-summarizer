from setuptools import setup, find_packages

setup(
    name="meeting-summarizer",
    version="1.0.0",
    description="Meeting Summarizer & Action Item Extractor",
    author="Sachin",
    url="https://github.com/jtsachingituser28/meeting-summarizer",
    packages=find_packages(),
    python_requires=">=3.8",
    keywords=["meeting", "summarizer", "nlp", "speech-recognition", "action-items"],
    install_requires=[
        "SpeechRecognition>=3.10.0",
        "pydub>=0.25.1",
        "spacy>=3.7.0",
        "streamlit>=1.37.0",
    ],
    entry_points={
        "console_scripts": [
            "meeting-summarizer=app:main",
        ],
    },
)
