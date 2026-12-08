import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
TOP_K = int(os.getenv("TOP_K", "5"))
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.35"))
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "llama-3.3-70b-versatile"

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
VERSIONS_DIR = DATA_DIR / "versions"
PROCESSED_DIR = DATA_DIR / "processed"
FAISS_DIR = DATA_DIR / "faiss"
FAISS_INDEX_PATH = FAISS_DIR / "schemes.index"
FAISS_METADATA_PATH = FAISS_DIR / "metadata.json"

for directory in (RAW_DIR, VERSIONS_DIR, PROCESSED_DIR, FAISS_DIR):
    directory.mkdir(parents=True, exist_ok=True)
