from app.ingestion.chunkers.base import BaseChunker
from app.ingestion.cleaners.base import BaseTextCleaner
from app.ingestion.loaders.base import BaseDocumentLoader
from app.models.document import Chunk, Document


class DocumentProcessor:
    def __init__(self, loader: BaseDocumentLoader, chunker: BaseChunker, cleaner: BaseTextCleaner):
        self.loader = loader
        self.chunker = chunker
        self.cleaner = cleaner

    def process(self, source: str) -> tupple[Document, list[Chunk]]:
        document = self.loader.load(source)

        cleaned_content = self.cleaner.clean(document.content)

        document = document.model_copy(
            update={
                "content": cleaned_content,
            }
        )

        chunks = self.chunker.chunk(document)

        return document, chunks
