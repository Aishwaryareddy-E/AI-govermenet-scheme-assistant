import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.rag.pipeline import RAGPipeline

pipeline = RAGPipeline()
for question in (
    "What documents are needed for PM-JAY?",
    "How to apply for PM-KISAN?",
    "What scholarships are available for SC students?",
):
    result = pipeline.answer(question)
    print(f"\nQ: {question}")
    print(f"A: {result['answer']}")
    print("Sources:", [source["name"] for source in result["sources"]])
