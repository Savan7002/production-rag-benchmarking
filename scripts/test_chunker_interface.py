from app.ingestion.chunkers.base import BaseChunker
from app.ingestion.chunkers.fixed_size import FixedSizeChunker
from app.ingestion.chunkers.sentence import SentenceChunker
from app.ingestion.loaders.text_loader import TextDocumentLoader


def run_chunker(name: str, chunker: BaseChunker, document: Document):
    chunks = chunker.chunk(document)

    print(f"\n{name}")
    print("-" * 40)
    print(f"Total chunks: {len(chunks)}")

    for chunk in chunks:
        print(
            f"Chunk {chunk.chunk_index}: "
            f"{len(chunk.content)} chars"
        )


loader = TextDocumentLoader()

document = loader.load(
    "data/raw/flutter_in_app_purchase.txt"
)

run_chunker(
    name="Fixed Size",
    chunker=FixedSizeChunker(
        chunk_size=100,
        chunk_overlap=20,
    ),
    document=document,
)

run_chunker(
    name="Sentence",
    chunker=SentenceChunker(
        chunk_size=100,
    ),
    document=document,
)
