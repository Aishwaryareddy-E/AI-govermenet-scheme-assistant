https://ai-govermenet-scheme-assistant-hpfoq3mxany9ptit5htnmz.streamlit.app/
# Government Scheme Chatbot

An AI-powered RAG (Retrieval-Augmented Generation) chatbot that answers questions about Indian government schemes using only verified official sources.

## Architecture

```
             GOVERNMENT SOURCES
                     |
                HTTP SCRAPER
                     |
              CHANGE DETECTION
                     |
             VERSIONED DATA
                     |
              CLEAN + CHUNK
                     |
                EMBEDDINGS
                     |
                  FAISS
                     |
                    RAG
                     |
                 GROQ LLM
                     |
USER --> STREAMLIT --> FASTAPI --> ANSWER + SOURCES --> USER
```

### Automatic Update System

```
GitHub Actions (weekly)
      |
HTTP Scraper
      |
Compare old vs new
      |
New/changed schemes only
      |
Re-embed
      |
Update FAISS
```

## Features

- **Verified answers only** - The chatbot answers exclusively from collected government data. It will never fabricate eligibility criteria, benefits, or documents.
- **Source transparency** - Every answer includes official source URLs so users can verify the information themselves.
- **Conversation memory** - Follow-up questions work contextually (e.g., asking about a specific state after asking about scholarships).
- **Change detection** - The scraper detects when scheme information changes and only re-processes modified content.
- **Versioned data** - All historical versions of scheme data are preserved.
- **Local embeddings** - Uses `all-MiniLM-L6-v2` model locally (no API cost for embeddings).
- **Relevance threshold** - Only context above a similarity threshold is sent to the LLM, preventing irrelevant information from influencing answers.
- **Automatic updates** - GitHub Actions runs the scraper weekly and commits changes.

## Tech Stack

| Component | Technology |
-----------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI |
| LLM | Groq (llama-3.3-70b-versatile) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2, local) |
| Vector Store | FAISS (CPU) |
| Scraping | httpx + BeautifulSoup |
| Automation | GitHub Actions |

## Project Structure

```
government-scheme-chatbot/
├── .github/workflows/
│   └── update_schemes.yml      # Weekly auto-update
├── data/
│   ├── raw/                    # Raw scraped HTML/JSON
│   ├── versions/               # Versioned scheme JSON files
│   │   └── SCHEME_001/
│   │       └── 2026-08-31.json
│   ├── processed/              # Cleaned/structured data
│   └── faiss/                  # FAISS index + metadata
│       ├── schemes.index
│       └── metadata.json
├── src/
│   ├── scraper/
│   │   ├── scraper.py          # HTTP scraper for gov websites
│   │   └── seed_data.py        # Seed data (10 real schemes)
│   ├── processor/
│   │   ├── change_detector.py  # Hash-based change detection
│   │   ├── cleaner.py          # Text cleaning & validation
│   │   └── chunker.py          # Scheme chunking with metadata
│   ├── embeddings/
│   │   └── embedder.py         # Local sentence-transformer embeddings
│   ├── rag/
│   │   ├── faiss_store.py      # FAISS index build/search/update
│   │   └── pipeline.py         # RAG: retrieve + Groq generate
│   ├── api/
│   │   └── main.py             # FastAPI backend
│   └── utils/
│       └── config.py           # All configuration
├── scripts/
│   ├── build_index.py          # Initial knowledge base build
│   ├── update_knowledge_base.py # Incremental updates
│   └── test_rag.py             # End-to-end test
├── app.py                      # Streamlit frontend
├── requirements.txt
├── .env                        # Environment variables (not committed)
├── .gitignore
└── README.md
```

## Installation

### Prerequisites

- Python 3.10+
- A Groq API key from [console.groq.com](https://console.groq.com)

### Setup

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd government-scheme-chatbot

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# 5. Build the knowledge base
python scripts/build_index.py
```

## Running the Application

### Start the backend (FastAPI)

```bash
source venv/bin/activate
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

### Start the frontend (Streamlit)

In a separate terminal:

```bash
source venv/bin/activate
streamlit run app.py --server.port 8501
```

### API Documentation

Once FastAPI is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/chat` | Chat with the RAG system |

#### POST /chat

**Request body:**
```json
{
  "question": "What scholarships are available for SC students?",
  "conversation_history": [
    {"role": "user", "content": "Tell me about scholarships"},
    {"role": "assistant", "content": "Here are some scholarships..."}
  ]
}
```

**Response:**
```json
{
  "answer": "Based on the available government sources, the following scholarships are available for SC students...",
  "sources": [
    {"name": "Post-Matric Scholarship for SC Students", "url": "https://socialjustice.gov.in/..."}
  ],
  "chunks_used": 5
}
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Your Groq API key from console.groq.com |

## How the RAG System Works

1. **User asks a question** through the Streamlit interface.
2. **FastAPI** receives the request and passes it to the RAG pipeline.
3. The question is converted to an **embedding** using `all-MiniLM-L6-v2` (local model).
4. **FAISS** searches the vector index for the most similar chunks (top 5, above threshold 0.35).
5. Retrieved chunks (with metadata: scheme name, section, source URL) are assembled as **context**.
6. The context + question are sent to **Groq** with a strict system prompt that forbids hallucination.
7. Groq generates an answer that cites only the provided government information.
8. The answer and source links are returned to Streamlit and displayed to the user.

### Anti-Hallucination Measures

- The system prompt explicitly instructs Groq to answer ONLY from the provided context.
- A relevance threshold (0.35 cosine similarity) filters out irrelevant chunks.
- If no chunks pass the threshold, a fallback message directs users to official sources.
- Every answer includes source URLs for verification.

## Scraping

The scraper targets:
- **myScheme.gov.in** - Central government scheme portal
- **scholarships.gov.in** - National Scholarship Portal

The scraper:
1. Fetches scheme listing pages and extracts individual scheme URLs.
2. Visits each scheme's detail page and extracts structured information.
3. Computes a SHA-256 content hash for change detection.
4. New/changed schemes are versioned and saved (old versions are never overwritten).
5. Unchanged schemes are skipped entirely.

> Note: Many government websites use JavaScript rendering. The scraper includes a fallback to seed data for initial testing and when live scraping returns no results.

## Deployment

### Streamlit Community Cloud

1. Push the code to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io).
3. Connect your repository.
4. Set the secret `GROQ_API_KEY` in the app settings.
5. Deploy.

### Railway / Render / Fly.io

For the FastAPI backend, deploy using any Python-supporting platform:

1. Deploy the FastAPI app (`src/api/main.py`).
2. Set the `GROQ_API_KEY` environment variable.
3. Update the `API_URL` in `app.py` to point to your deployed backend.

### Running Both Services

Use a process manager like `supervisor` or `systemd` to run both uvicorn and streamlit on the same server.

## Testing

### Test retrieval (no Groq key needed)
```bash
python scripts/build_index.py
```

### Test full RAG pipeline (needs Groq key)
```bash
python scripts/test_rag.py
```

### Test questions to try

- "What scholarships are available for SC students?"
- "I'm a student from Karnataka with annual family income of Rs. 2 lakh. What schemes may I qualify for?"
- "What documents are needed for PM-JAY?"
- "How to apply for PM-KISAN?"
- "What health schemes are available for poor families?"
- "Tell me about Beti Bachao Beti Padhao"
- "What is not in your data?" (tests safety fallback)

## Limitations

1. **Source coverage** - Currently covers 10 seed schemes. The scraper can be extended to add more sources.
2. **JavaScript-rendered sites** - Some government websites require a headless browser for scraping. The seed data serves as a reliable fallback.
3. **State-specific schemes** - The current dataset focuses on central government schemes. State-specific schemes can be added by extending the sources list.
4. **No Docker** - This project intentionally avoids Docker for simplicity. All components run natively with Python.
5. **Groq dependency** - The LLM generation requires an active Groq API key and internet connection.
6. **Embedding model** - The local embedding model (all-MiniLM-L6-v2) works best for English text. For Hindi/regional language schemes, a multilingual model would be needed.

## Current Schemes in Knowledge Base

1. Post-Matric Scholarship for Scheduled Caste Students
2. Post-Matric Scholarship for Other Backward Classes
3. Pradhan Mantri Jan Arogya Yojana (PM-JAY)
4. National Means-cum-Merit Scholarship (NMMS)
5. Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)
6. Beti Bachao Beti Padhao (BBBP)
7. Pradhan Mantri Shram Yogi Maan-dhan (PM-SYM)
8. Pradhan Mantri Ujjwala Yojana (PMUY)
9. Atal Pension Yojana (APY)
10. Swachh Bharat Mission - Gramin (SBM-G)

## License

MIT
