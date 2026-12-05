from fastapi import FastAPI
from app.api.query import router as query_router
from app.api.benchmark import router as benchmark_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Production RAG", version="1.0")
app.include_router(query_router, prefix="/api")
app.include_router(benchmark_router, prefix="/api")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "production-rag", }
