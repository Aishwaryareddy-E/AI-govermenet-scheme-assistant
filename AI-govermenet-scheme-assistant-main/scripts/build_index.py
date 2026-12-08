import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.processor.chunker import chunk_scheme
from src.processor.cleaner import validate_scheme
from src.rag.faiss_store import FAISSStore
from src.scraper.seed_data import SEED_SCHEMES
from src.utils.config import PROCESSED_DIR

chunks = []
for scheme in SEED_SCHEMES:
    if not validate_scheme(scheme):
        continue
    chunks.extend(chunk_scheme(scheme))

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
(PROCESSED_DIR / "chunks.json").write_text(
    __import__("json").dumps(chunks, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

store = FAISSStore()
store.build(chunks)
print(f"Built FAISS index with {len(chunks)} chunks from {len(SEED_SCHEMES)} schemes.")
