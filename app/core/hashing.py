import hashlib


def generate_document_id(source: str) -> str:
    normalized_source = source.strip().lower()

    return hashlib.sha256(normalized_source.encode("utf-8")).hexdigest()


def generate_content_hash(content: str) -> str:
    normalized_content = content.strip()

    return hashlib.sha256(normalized_content.encode("utf-8")).hexdigest()


def generate_chunk_id(document_id: str, chunk_content: str) -> str:
    normalized_chunk_content = chunk_content.strip()

    raw_value = f"${document_id}:{normalized_chunk_content}"

    return hashlib.sha256(raw_value.encode("utf-8")).hexdigest()
