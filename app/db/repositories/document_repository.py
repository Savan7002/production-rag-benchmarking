from app.models.document import Document, Chunk
from app.db.models import DocumentDB, ChunkDB

from sqlalchemy.ext.asyncio import AsyncSession


class DocumentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_document(self, document: Document) -> DocumentDB:
        db_document = DocumentDB(
            id=document.id,
            title=document.title,
            source=document.source,
            source_type=document.source_type,
            content=document.content,
            content_hash=document.content_hash,
            metadata_=document.metadata,
            created_at=document.created_at,
        )
        self.session.add(db_document)

        return db_document

    async def save_chunk(self, chunks: list[Chunk], embeddings: list[list[float]]) -> list[ChunkDB]:
        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings must have the same length")

        db_chunks: list[ChunkDB] = []

        for chunk, embedding in zip(chunks, embeddings):
            db_chunk = ChunkDB(
                id=chunk.id,
                document_id=chunk.document_id,
                content=chunk.content,
                chunk_index=chunk.chunk_index,
                metadata_=chunk.metadata,
                embedding=embedding,
                created_at=chunk.created_at,
            )

            self.session.add(db_chunk)
            db_chunks.append(db_chunk)

        return db_chunks
