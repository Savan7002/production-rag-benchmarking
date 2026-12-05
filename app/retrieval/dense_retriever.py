from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import ChunkDB


class DenseRetriever:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def search(self, query_embedding: list[float], top_k: int = 5) -> list[tuple[ChunkDB, float]]:
        distance = ChunkDB.embedding.cosine_distance(query_embedding)

        statement = (select(ChunkDB, distance.label("distance")).options(selectinload(ChunkDB.document)).where(ChunkDB.embedding.is_not(None)).order_by(distance).limit(top_k))

        result = await self.session.execute(statement)

        rows = result.all()

        return [
            (
                chunk,
                1 - distance_value,
            )
            for chunk, distance_value in rows
        ]
