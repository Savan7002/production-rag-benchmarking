import re

from app.core.hashing import generate_chunk_id
from app.ingestion.chunkers.base import BaseChunker
from app.models.document import Document, Chunk


class SentenceChunker(BaseChunker):
    def __init__(self, chunk_size: int = 500):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        self.chunk_size = chunk_size

    def chunk(self, document: Document) -> list[Chunk]:
        sentences = self._split_sentences(document.content)

        chunks: list[Chunk] = []
        current_sentences: list[str] = []

        chunk_index = 0

        for sentence in sentences:
            candidate = " ".join(current_sentences + [sentence])

            if current_sentences and len(candidate) > self.chunk_size:
                chunk_content = " ".join(current_sentences).strip()

                chunks.append(self._create_chunk(document=document, content=chunk_content, chunk_index=chunk_index))

                chunk_index += 1
                current_sentences = [sentence]
            else:
                current_sentences.append(sentence)

        if current_sentences:
            chunk_content = " ".join(current_sentences).strip()

            chunks.append(self._create_chunk(document=document, content=chunk_content, chunk_index=chunk_index))

        return chunks

    def _split_sentences(self, text: str) -> list[str]:
        text = text.strip()

        sentences = re.split(r"(?<=[.!?])\s+", text)

        return [
            sentence.strip()
            for sentence in sentences
            if sentence.strip()
        ]

    def _create_chunk(self, document: Document, content: str, chunk_index: int) -> Chunk:

        return Chunk(
            id=generate_chunk_id(document.id, content),
            document_id=document.id,
            content=content,
            chunk_index=chunk_index,
            metadata={
                "chunking_strategy": "sentence",
                "target_chunk_size": self.chunk_size,
            }
        )
