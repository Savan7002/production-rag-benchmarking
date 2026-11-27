from app.ingestion.loaders.text_loader import TextDocumentLoader
from app.ingestion.chunkers.fixed_size import FixedSizeChunker

loader = TextDocumentLoader()

try:
    document = loader.load("data/raw/flutter_in_app_purchase.txt")

    chunker = FixedSizeChunker(chunk_size=100, chunk_overlap=20)

    chunks = chunker.chunk(document)

    print(f"Total chunks: {len(chunks)}")

    for chunk in chunks:
        print("\n--------------------")
        print(f"Index: {chunk.chunk_index}")
        print(f"ID: {chunk.id}")
        print(f"Length: {len(chunk.content)}")
        print("Content:")
        print(chunk.content)

    print("ID:")
    print(document.id)

    print("\nTitle:")
    print(document.title)

    print("\nSource:")
    print(document.source)

    print("\nContent hash:")
    print(document.content_hash)
except Exception as e:
    print(type(e).__name__)
    print(e)
