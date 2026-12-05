from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import ChunkDB


class KeywordRetriever:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def search(self, query: str, top_k: int = 5) -> list[tupple[ChunkDB, float]]:
        search_vector = func.to_tsvector("english", ChunkDB.content)
        search_query = func.plainto_tsquery("english", query)

        rank = func.ts_rank(search_vector, search_query)

        statement = (select(ChunkDB, rank.label("rank")).options(selectinload(ChunkDB.document)).where(search_vector.op("@@")(search_query)).order_by(rank.desc()).limit(top_k))

        result = await self.session.execute(statement)

        return result.all()
