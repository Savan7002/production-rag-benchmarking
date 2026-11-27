from abc import ABC, abstractmethod

from app.models import document
from app.models.document import Document


class BaseDocumentLoader(ABC):

    @abstractmethod
    def load(self, source: str) -> Document:
        pass
