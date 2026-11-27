from abc import ABC, abstractmethod

from app.models.document import Document


class BaseChunker(ABC):

    @abstractmethod
    def chunk(self, document: Document) -> list[Chunk]:
        pass

