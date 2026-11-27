from app.ingestion.processor import DocumentProcessor
from app.ingestion.chunkers.sentence import SentenceChunker

from app.ingestion.cleaners.basic import BasicTextCleaner
from app.ingestion.loaders.text_loader import TextDocumentLoader


processor = DocumentProcessor(
    loader=TextDocumentLoader(),
    chunker=SentenceChunker(chunk_size=100),
    cleaner=BasicTextCleaner(),
)

document, chunks = processor.process(
    "data/raw/flutter_in_app_purchase.txt"
)

print("DOCUMENT")
print("-" * 40)
print(f"Title: {document.title}")
print(f"Content hash: {document.content_hash}")

print("\nCHUNKS")
print("-" * 40)

for chunk in chunks:
    print(
        f"Chunk {chunk.chunk_index}: "
        f"{len(chunk.content)} chars"
    )
    print(f"Metadata: {chunk.metadata}")
    print(chunk.content)
    print()
