import json

from src.processor.change_detector import content_hash
from src.scraper.seed_data import SEED_SCHEMES
from src.utils.config import RAW_DIR, VERSIONS_DIR


def scrape_seed_schemes() -> list[dict]:
    changed = []
    for scheme in SEED_SCHEMES:
        cleaned = dict(scheme)
        digest = content_hash(cleaned)
        raw_path = RAW_DIR / f"{scheme['scheme_id']}.json"
        raw_path.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8")

        scheme_dir = VERSIONS_DIR / scheme["scheme_id"]
        scheme_dir.mkdir(parents=True, exist_ok=True)
        version_files = list(scheme_dir.glob("*.json"))
        if any(json.loads(path.read_text(encoding="utf-8")).get("_hash") == digest for path in version_files):
            continue

        from datetime import date

        version_path = scheme_dir / f"{date.today().isoformat()}.json"
        record = dict(cleaned)
        record["_hash"] = digest
        version_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        changed.append(cleaned)
    return changed
