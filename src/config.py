"""
src/config.py
Central configuration: tunable thresholds, model names, paths.
"""
import os
from pathlib import Path

# ── Directory Paths ────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DB_PATH = str(BASE_DIR / "chroma_db")

# ── Gemini Model Names ─────────────────────────────────────────────────────────
GEMINI_CHAT_MODEL = "models/gemini-2.5-flash"
GEMINI_EMBED_MODEL = "models/gemini-embedding-001"

# ── RAG Pipeline Settings ──────────────────────────────────────────────────────
CHUNK_SIZE = 500          # characters per chunk
CHUNK_OVERLAP = 50        # overlapping characters between chunks
TOP_K_RESULTS = 3         # number of chunks to retrieve per query

# ── Escalation Thresholds ──────────────────────────────────────────────────────
# Cosine similarity score below this triggers escalation
CONFIDENCE_THRESHOLD = 0.40

# Number of consecutive frustrated turns before auto-escalation
FRUSTRATION_TURN_LIMIT = 3

# Keywords that always trigger sensitive-issue escalation regardless of score
SENSITIVE_KEYWORDS = [
    "refund",
    "chargeback",
    "duplicate charge",
    "billing dispute",
    "legal",
    "lawsuit",
    "lawyer",
    "attorney",
    "fraud",
    "stolen",
    "unauthorized charge",
    "cancel account",
    "delete account",
    "data breach",
    "gdpr request",
    "erasure request",
    "account hacked",
    "complaint",
    "regulatory",
]

# ── Persona Labels ─────────────────────────────────────────────────────────────
PERSONAS = {
    "Technical Expert": "🔧",
    "Frustrated User": "😤",
    "Business Executive": "💼",
}

# ── Supported File Extensions ──────────────────────────────────────────────────
SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf"}

# ── LLM Generation Settings ───────────────────────────────────────────────────
CLASSIFIER_TEMPERATURE = 0.1
GENERATOR_TEMPERATURE = 0.2
