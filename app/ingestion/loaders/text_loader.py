from pathlib import Path
from app.core.hashing import (generate_document_id, generate_content_hash)

from app.ingestion.loaders.base import BaseDocumentLoader
from app.models.document import Document


class TextDocumentLoader(BaseDocumentLoader):

    def load(self, source: str) -> Document:
        path = Path(source)

        if not path.exists():
            raise FileNotFoundError(
                f"Document not found: {source}"
            )

        if not path.is_file():
            raise ValueError(f"Source is not a valid file: {source}")

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(
                f"Unable to decode file: {source}"
            ) from exc

        content = content.strip()

        if not content:
            raise ValueError(f"Content cannot be empty: {source}")

        resolved_path = path.resolve()

        return Document(
            id=generate_document_id(str(resolved_path)),
            title=path.stem,
            source=str(resolved_path),
            content=content,
            content_hash=generate_content_hash(content),
            source_type="text",
            metadata={"filename": path.name, "extension": path.suffix},
        )
