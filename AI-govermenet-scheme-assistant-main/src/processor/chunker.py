from src.processor.cleaner import clean_text


def chunk_scheme(scheme: dict) -> list[dict]:
    chunks = []
    fields = (
        ("Overview", "description"),
        ("Eligibility", "eligibility"),
        ("Benefits", "benefits"),
        ("Documents", "documents"),
        ("How to apply", "application"),
    )
    for section, field in fields:
        text = clean_text(str(scheme.get(field, "")))
        if not text:
            continue
        chunks.append({
            "scheme_id": scheme["scheme_id"],
            "scheme_name": scheme["name"],
            "category": scheme.get("category", ""),
            "section": section,
            "text": f"{scheme['name']} - {section}: {text}",
            "url": scheme["url"],
        })
    return chunks
