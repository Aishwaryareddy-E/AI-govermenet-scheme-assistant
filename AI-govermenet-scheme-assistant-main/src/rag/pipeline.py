from groq import Groq
from groq import APIConnectionError, AuthenticationError, BadRequestError, RateLimitError

from src.rag.faiss_store import FAISSStore
from src.utils.config import GROQ_API_KEY, LLM_MODEL, SIMILARITY_THRESHOLD, TOP_K


SYSTEM_PROMPT = (
    "You are a government scheme assistant for India. Answer ONLY from the retrieved official-source "
    "information provided in the context. Never invent eligibility, benefits, documents, or application "
    "steps. If the context is insufficient, say that the information is not available and recommend "
    "checking the official source. Do not present approximate rules as guaranteed. Keep answers concise "
    "and mention that eligibility and procedures should be confirmed with the administering authority."
)


class RAGPipeline:
    def __init__(self):
        self.store = FAISSStore()
        placeholder = GROQ_API_KEY.lower() in ("", "gsk_your_api_key_here") or "your_api_key" in GROQ_API_KEY.lower()
        self.client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY and not placeholder else None

    def answer(self, question: str, conversation_history: list | None = None) -> dict:
        chunks = self.store.search(question, TOP_K)
        chunks = [chunk for chunk in chunks if chunk["score"] >= SIMILARITY_THRESHOLD]
        if not chunks:
            return {
                "answer": "I could not find relevant verified information for that question in the current knowledge base. Please check the official scheme websites or rephrase with the scheme name.",
                "sources": [],
                "chunks_used": 0,
            }

        context = "\n\n".join(
            f"[{chunk['scheme_name']} - {chunk['section']}] {chunk['text']}\nSource: {chunk['url']}"
            for chunk in chunks
        )
        history_text = ""
        if conversation_history:
            history_text = "\n".join(
                f"{item.get('role', 'user').upper()}: {item.get('content', '')}"
                for item in conversation_history[-6:]
            )

        sources = []
        seen = set()
        for chunk in chunks:
            key = (chunk["scheme_name"], chunk["url"])
            if key not in seen:
                seen.add(key)
                sources.append({"name": chunk["scheme_name"], "url": chunk["url"]})

        if self.client is None:
            answer = "Groq is not configured. Retrieved official information:\n\n" + "\n\n".join(
                f"{chunk['scheme_name']} - {chunk['section']}: {chunk['text'].split(': ', 1)[-1]}" for chunk in chunks
            )
        else:
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Conversation:\n{history_text}\n\nContext:\n{context}\n\nQuestion:\n{question}"},
            ]
            try:
                completion = self.client.chat.completions.create(
                    model=LLM_MODEL,
                    messages=messages,
                    temperature=0.1,
                    max_tokens=700,
                )
                answer = completion.choices[0].message.content
            except (AuthenticationError, BadRequestError, APIConnectionError, RateLimitError) as exc:
                answer = (
                    "The AI generation service is temporarily unavailable. "
                    "The following verified information was retrieved:\n\n"
                    + "\n\n".join(
                        f"{chunk['scheme_name']} - {chunk['section']}: "
                        f"{chunk['text'].split(': ', 1)[-1]}"
                        for chunk in chunks
                    )
                )

        return {"answer": answer, "sources": sources, "chunks_used": len(chunks)}
