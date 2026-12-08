import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.processor.chunker import chunk_scheme
from src.rag.faiss_store import FAISSStore
from src.scraper.scraper import scrape_seed_schemes
from src.scraper.seed_data import SEED_SCHEMES

changed = scrape_seed_schemes()
if not changed:
    print("No scheme changes detected.")
else:
    chunks = []
    for scheme in SEED_SCHEMES:
        chunks.extend(chunk_scheme(scheme))
    store = FAISSStore()
    store.build(chunks)
    print(f"Updated knowledge base for {len(changed)} changed schemes.")
