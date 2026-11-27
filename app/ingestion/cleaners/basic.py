import re
from app.ingestion.cleaners.base import BaseTextCleaner


class BasicTextCleaner(BaseTextCleaner):
    def clean(self, text: str) -> str:
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        text = re.sub(
            r"[ \t]+",
            " ",
            text,
        )

        text = re.sub(
            r"\n{3,}",
            "\n\n",
            text,
        )

        return text.strip()
