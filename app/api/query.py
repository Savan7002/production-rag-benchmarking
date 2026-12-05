from fastapi import APIRouter
from app.api.models import QueryRequest, QueryResponse, SourceResponse
from app.db.database import AsyncSessionLocal
from app.embeddings.sentence_transformer import SentenceTransformerEmbeder
from app.generation.ollama_generator import OllamaGenerator
from app.rag import rag_service
from app.rag.rag_service import RAGService
from app.retrieval.dense_retriever import DenseRetriever
from app.retrieval.keyword_retriever import KeywordRetriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.reranker import CrossEncoderReranker

router = APIRouter()

embedder = SentenceTransformerEmbeder()
reranker = CrossEncoderReranker()
generator = OllamaGenerator()


@router.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    async with AsyncSessionLocal() as session:
        dense = DenseRetriever(session)
        keyword = KeywordRetriever(session)
        hybrid = HybridRetriever(dense_retriever=dense, keyword_retriever=keyword)

        rag_service = RAGService(embedder=embedder, generator=generator, retriever=hybrid, reranker=reranker)

        result = await rag_service.answer(question=request.question)

        return result
