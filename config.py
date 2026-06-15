"""Central configuration for The Unofficial Guide RAG pipeline."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = BASE_DIR / "documents"
RAW_DIR = BASE_DIR / "data" / "raw"
CLEANED_DIR = BASE_DIR / "data" / "cleaned"
CHUNKS_PATH = BASE_DIR / "data" / "chunks.json"
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K = 5
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150

GROQ_MODEL = "llama-3.3-70b-versatile"
MAX_DISTANCE = 0.65
