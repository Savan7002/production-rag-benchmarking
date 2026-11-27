from abc import ABC, abstractmethod


class BaseEmbeder(ABC):

    @abstractmethod
    def embed_text(self, text: str) -> list[float]:
        pass

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        pass
