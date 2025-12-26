import hashlib
import time


def generate_document_hash(file_content: bytes, filename: str) -> str:
    timestamp = str(time.time())
    unique_string = f"{filename}_{timestamp}"
    content_hash = hashlib.sha256(file_content).hexdigest()[:16]
    name_hash = hashlib.md5(unique_string.encode()).hexdigest()[:8]
    return f"{content_hash}_{name_hash}"
