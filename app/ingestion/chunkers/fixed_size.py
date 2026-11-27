from app.core.hashing import generate_chunk_id
from app.models.document import Document, Chunk
from app.ingestion.chunkers.base import BaseChunker


class FixedSizeChunker(BaseChunker):
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        if chunk_size < 0:
            raise ValueError("chunk_size must be greater then 0")
        if chunk_overlap < 0:
            raise ValueError("chunk_overlap must be greater then 0")
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be less then chunk_size")

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(self, document: Document) -> list[Chunk]:
        text = document.content.strip()

        chunks: list[Chunk] = []

        start = 0
        chunk_index = 0

        while start < len(text):
            end = start + self.chunk_size

            chunk_content = text[start:end].strip()

            if chunk_content:
                chunk = Chunk(
                    id=generate_chunk_id(document.id, chunk_content),
                    document_id=document.id,
                    content=chunk_content,
                    chunk_index=chunk_index,
                    metadata={
                        "chunk_size": self.chunk_size,
                        "chunk_overlap": self.chunk_overlap,
                    },
                )

                chunks.append(chunk)

                chunk_index += 1

            start += self.chunk_size - self.chunk_overlap

        return chunks
