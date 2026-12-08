import hashlib
import json


def content_hash(scheme: dict) -> str:
    payload = json.dumps(scheme, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
