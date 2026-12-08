import re


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def validate_scheme(scheme: dict) -> bool:
    required = ("scheme_id", "name", "description", "eligibility", "benefits", "documents", "application", "url")
    return all(clean_text(str(scheme.get(field, ""))) for field in required)
