from app.models.document import Document, Chunk
from app.core.hashing import (generate_document_id, generate_content_hash, generate_chunk_id)

source = "https://docs.flutter.dev/"
content = "Flutter documentation about in-app purchases."
chunk_content = (
    "The in_app_purchase plugin provides APIs for purchases."
)

document = Document(
    id=generate_document_id(source),
    title="Flutter In-App Purchase",
    source=source,
    content=content,
    content_hash=generate_content_hash(content),
    source_type="web",
    metadata={
        "category": "payments",
        "framework": "flutter",
    },
)

chunk = Chunk(
    id=generate_chunk_id(document.id, chunk_content),
    document_id=document.id,
    content=chunk_content,
    chunk_index=0,
    metadata={
        "section": "Overview",
    },
)

print("Document ID:")
print(document.id)

print("\nContent Hash:")
print(document.content_hash)

print("\nChunk:")
print(chunk)
