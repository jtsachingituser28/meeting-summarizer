# ============================================================
#  Meeting Summarizer & Action Item Extractor — Makefile
# ============================================================

.PHONY: help install setup test run web clean lint

PYTHON := python3
PIP := pip
VENV := venv

help: ## Show available commands
	@echo ""
	@echo "  Meeting Summarizer — Available Commands"
	@echo "  ========================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
	@echo ""

install: ## Install all dependencies
	$(PIP) install -r requirements.txt
	$(PYTHON) -m spacy download en_core_web_sm

setup: ## Create virtual environment and install dependencies
	$(PYTHON) -m venv $(VENV)
	@echo "Activate with: source $(VENV)/bin/activate"
	@echo "Then run: make install"

test: ## Run all unit tests
	pytest tests/ -v

test-cov: ## Run tests with coverage report
	pytest tests/ -v --cov=src --cov-report=term-missing --cov-report=html

run: ## Run CLI with sample transcript
	$(PYTHON) app.py --text sample/sample_transcript.txt --format markdown

run-audio: ## Run CLI with an audio file (usage: make run-audio FILE=meeting.wav)
	$(PYTHON) app.py --audio $(FILE) --format markdown

web: ## Launch Streamlit web interface
	streamlit run streamlit_app.py

lint: ## Check code style with flake8
	flake8 src/ app.py streamlit_app.py --max-line-length=100 --ignore=E501,W503

clean: ## Remove generated files and caches
	rm -rf output/
	rm -rf __pycache__ src/__pycache__ tests/__pycache__
	rm -rf .pytest_cache htmlcov .coverage
	rm -rf *.egg-info dist build
	@echo "Cleaned!"
