from fastapi import FastAPI

app = FastAPI(title="Production RAG", version="1.0")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "production-rag", }
