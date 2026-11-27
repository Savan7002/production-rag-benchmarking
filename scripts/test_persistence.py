import asyncio

from app.db.database import AsyncSessionLocal
from app.db.repositories.document_repository import (
    DocumentRepository,
)
from app.embeddings.sentence_transformer import (
    SentenceTransformerEmbeder,
)
from app.ingestion.chunkers.sentence import SentenceChunker
from app.ingestion.cleaners.basic import BasicTextCleaner
from app.ingestion.loaders.text_loader import TextDocumentLoader
from app.ingestion.processor import DocumentProcessor


async def main():
    processor = DocumentProcessor(
        loader=TextDocumentLoader(),
        cleaner=BasicTextCleaner(),
        chunker=SentenceChunker(chunk_size=100),
    )

    document, chunks = processor.process("data/raw/google_play_billing.txt")

    embedder = SentenceTransformerEmbeder()

    embeddings = embedder.embed_batch([chunk.content for chunk in chunks])

    async with AsyncSessionLocal() as session:
        repository = DocumentRepository(session)

        await  repository.save_document(document)

        await repository.save_chunk(chunks, embeddings)

        await session.commit()

    print(
        f"Saved document: {document.id}"
    )

    print(
        f"Saved chunks: {len(chunks)}"
    )

asyncio.run(main())
