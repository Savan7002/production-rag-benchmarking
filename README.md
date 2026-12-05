# Production RAG with Benchmarking

A production-oriented Retrieval-Augmented Generation system built to evaluate retrieval quality, reranking, grounded generation, abstention behavior, latency, and citation support.

The project uses Flutter and Google Play Billing documentation as a focused technical-support knowledge base.

## Why this project exists

Many RAG demos stop at:

```text
Document → Embedding → Vector Search → LLM
```

This project goes further by treating RAG as an engineering system that needs measurable retrieval quality, generation evaluation, observability, citations, abstention handling, and production APIs.

The system compares multiple retrieval strategies and measures the trade-off between relevance quality and latency.

## Architecture

```text
Raw Documents
      ↓
Document Loader
      ↓
Text Cleaner
      ↓
Sentence Chunker
      ↓
SentenceTransformer Embeddings
      ↓
PostgreSQL + pgvector
      ↓
 ┌───────────────────────────┐
 │                           │
Dense Retrieval       Keyword Retrieval
 │                     PostgreSQL FTS
 └─────────────┬─────────────┘
               ↓
       Reciprocal Rank Fusion
               ↓
       Cross-Encoder Reranker
               ↓
          Top Contexts
               ↓
          Prompt Builder
               ↓
        Ollama / Llama 3.2 1B
               ↓
        Grounded RAG Answer
               ↓
 Answer + Sources + Timing + Trace
```

## Technology Stack

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy Async
- PostgreSQL 17
- pgvector
- Alembic
- httpx

### AI / Retrieval

- SentenceTransformers
- `sentence-transformers/all-MiniLM-L6-v2`
- 384-dimensional embeddings
- PostgreSQL Full-Text Search
- Reciprocal Rank Fusion
- `cross-encoder/ms-marco-MiniLM-L-6-v2`
- Ollama
- Llama 3.2 1B

### Frontend

- React
- Vite
- CSS

### Infrastructure

- Docker
- Docker Compose
- GitHub Actions
- pytest
- pytest-asyncio

## Document Processing Pipeline

Documents pass through a modular ingestion pipeline:

```text
Loader
→ Cleaner
→ Chunker
→ Embedder
→ Database
```

The project includes:

- stable document IDs
- content hashing
- stable chunk IDs
- text normalization
- fixed-size chunking
- sentence-based chunking
- metadata persistence

Sentence-based chunking is currently used for the benchmark corpus because it preserves semantic boundaries better than naive fixed-character splitting.

## Vector Storage

Embeddings are stored in PostgreSQL using pgvector:

```text
embedding vector(384)
```

An HNSW index is used for approximate nearest-neighbor retrieval with cosine distance.

## Retrieval Strategies

### Dense Retrieval

Semantic search using MiniLM embeddings and pgvector cosine similarity.

### Keyword Retrieval

PostgreSQL Full-Text Search using:

```text
to_tsvector
plainto_tsquery
ts_rank
```

### Hybrid Retrieval

Dense and keyword rankings are combined using Reciprocal Rank Fusion.

RRF was chosen because dense similarity scores and PostgreSQL keyword scores use different numeric scales and should not be combined directly.

### Cross-Encoder Reranking

The hybrid retriever first returns a broader candidate set.

A cross-encoder then jointly scores:

```text
(query, candidate chunk)
```

and produces the final ranked contexts.

This significantly improved top-result ranking quality.

## Retrieval Benchmark

The retrieval pipeline was evaluated using a golden dataset with stable relevant chunk IDs.

### Metrics

- Recall@1
- Recall@3
- Precision@1
- Precision@3
- Mean Reciprocal Rank
- Latency

### Results

| Strategy | Recall@1 | Recall@3 | Precision@1 | Precision@3 | MRR |
|---|---:|---:|---:|---:|---:|
| Dense | 0.81 | 1.00 | 0.88 | 0.38 | 0.94 |
| Hybrid | 0.81 | 1.00 | 0.88 | 0.38 | 0.94 |
| Hybrid + Cross-Encoder | **0.94** | **1.00** | **1.00** | 0.38 | **1.00** |

The cross-encoder improved:

```text
Recall@1     0.81 → 0.94
Precision@1  0.88 → 1.00
MRR          0.94 → 1.00
```

The benchmark demonstrates that reranking improves first-result relevance at the cost of additional inference latency.

Benchmark output is stored at:

```text
evaluation/results/retrieval_benchmark.json
```

## RAG Generation

The top reranked contexts are passed to a local Ollama model.

Current model:

```text
llama3.2:1b
```

A lightweight 1B model was intentionally used due to local hardware constraints.

The model is instructed to generate answers only from retrieved context.

## Abstention

The system avoids generation when retrieval confidence is too low.

The current implementation uses the top cross-encoder score as an empirical threshold.

Example:

```text
Relevant technical query
top reranker score: positive
→ generate answer

Out-of-domain query
top reranker score: strongly negative
→ abstain
```

Example out-of-domain questions:

```text
Who is the president of France?
What is the capital of Japan?
```

return:

```text
I do not have enough information.
```

without invoking the generation model.

## Generation Evaluation

Generation is evaluated separately from retrieval.

This is important because correct retrieval does not guarantee a correct final answer.

### Metrics

- Abstention Accuracy
- Fact Coverage
- Citation Support

### Current Results

| Metric | Result |
|---|---:|
| Abstention Accuracy | 71.43% |
| Average Fact Coverage | 60.00% |
| Average Citation Support | **100.00%** |

### Interpretation

Citation support reaching 100% means the retrieval system successfully provides the evidence required to answer the evaluation questions.

Fact coverage is lower because the lightweight Llama 3.2 1B model occasionally refuses to answer despite having the correct context.

This isolates the current system bottleneck:

```text
Retrieval / Reranking   → Strong
Citation Grounding      → Strong
Generation Quality      → Primary limitation
```

Generation results are stored at:

```text
evaluation/results/generation_benchmark.json
```

## Observability

Every RAG request reports stage-level timing.

Example:

```json
{
  "embedding_ms": 13.28,
  "retrieval_ms": 11.75,
  "rerank_ms": 10.27,
  "generation_ms": 187.0,
  "total_ms": 222.42
}
```

Each request also includes a trace:

```json
{
  "question": "What is BillingClient used for?",
  "candidate_count": 5,
  "final_context_count": 2,
  "top_reranker_score": 8.4053
}
```

This makes it possible to determine whether a failure originated in:

```text
Embedding
Retrieval
Reranking
Generation
Abstention
```

instead of treating the RAG system as a black box.

## API

### Health Check

```http
GET /health
```

### Query RAG

```http
POST /api/query
```

Request:

```json
{
  "question": "What products can the Flutter plugin sell?"
}
```

Response:

```json
{
  "answer": "The Flutter plugin can sell consumable products, non-consumable products, and subscriptions.",
  "sources": [
    {
      "title": "flutter_in_app_purchase",
      "source": "data/raw/flutter_in_app_purchase.txt",
      "chunk_id": "...",
      "content": "...",
      "score": 4.197
    }
  ],
  "abstained": false,
  "timing": {
    "embedding_ms": 13.0,
    "retrieval_ms": 10.0,
    "rerank_ms": 11.0,
    "generation_ms": 180.0,
    "total_ms": 214.0
  },
  "trace": {
    "candidate_count": 5,
    "final_context_count": 2,
    "top_reranker_score": 4.197
  }
}
```

### Benchmark

```http
GET /api/benchmark
```

Returns persisted retrieval and generation benchmark results.

## Frontend

The React dashboard contains three views.

### Ask

- query input
- generated answer
- source chunks
- grounded / abstained status
- latency metrics

### Benchmark

Displays:

- Dense retrieval
- Hybrid retrieval
- Hybrid + Reranker
- Recall
- Precision
- MRR
- generation evaluation

### Trace

Displays:

- query
- candidate count
- final context count
- top reranker score
- stage-level latency
- retrieved source chunks

## Running Locally

### 1. Create environment

```bash
python -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start PostgreSQL

```bash
docker compose up -d db
```

The local PostgreSQL mapping is:

```text
localhost:5433 → container:5432
```

### 4. Start Ollama

Make sure Ollama is running and the model is available:

```bash
ollama list
```

The project currently uses:

```text
llama3.2:1b
```

### 5. Start FastAPI

```bash
uvicorn app.main:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Start React

```bash
cd frontend
npm install
npm run dev
```

## Running With Docker

Build and start:

```bash
docker compose up -d --build
```

Services:

```text
production-rag-db
production-rag-api
```

Inside Docker, PostgreSQL is accessed using:

```text
db:5432
```

rather than:

```text
localhost:5433
```

Ollama currently runs on the host machine.

The API container accesses it through:

```text
http://host.docker.internal:11434
```

## Testing

Run:

```bash
pytest tests/test_api.py -v
```

Current lightweight API tests cover:

- health endpoint
- `/api/query` request validation

Heavy integration tests requiring Ollama and model inference are intentionally kept outside CI.

## Continuous Integration

GitHub Actions runs lightweight tests on:

```text
push
pull request
```

Workflow:

```text
.github/workflows/ci.yml
```

The CI pipeline:

```text
Checkout
→ Setup Python
→ Install dependencies
→ Run pytest
```

## Project Structure

```text
production_rag/
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── embeddings/
│   ├── evaluation/
│   ├── generation/
│   ├── ingestion/
│   ├── models/
│   ├── rag/
│   └── retrieval/
│
├── data/
│   └── raw/
│
├── evaluation/
│   ├── datasets/
│   └── results/
│
├── frontend/
├── scripts/
├── tests/
├── alembic/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Engineering Findings

Several useful findings emerged during development.

### Hybrid retrieval did not automatically outperform dense retrieval

On the current small corpus, Dense and Hybrid retrieval produced identical evaluation metrics.

This is a useful reminder that adding architectural complexity does not guarantee measurable improvement.

### Reranking produced a measurable gain

The cross-encoder corrected cases where the correct result appeared at rank 2 and moved it to rank 1.

### Retrieval and generation must be evaluated independently

The system achieved 100% citation support but only 60% answer fact coverage.

This showed that the retrieved evidence was correct while the generation model remained the limiting component.

### Abstention can reduce unnecessary generation

Out-of-domain queries are rejected before LLM inference, reducing latency and compute.

### First-request latency is significantly higher

Model initialization and warm-up noticeably affect the first request.

Subsequent requests are substantially faster.

## Limitations

- Evaluation corpus is currently small.
- Domain coverage is focused on Flutter and Google Play Billing.
- The local generator is Llama 3.2 1B.
- Current abstention threshold is empirically chosen rather than formally calibrated.
- Generation evaluation currently uses deterministic fact coverage instead of a larger judge model.
- Ollama remains a host dependency in the Docker setup.
- Production authentication and rate limiting are not yet implemented.

## Future Improvements

- Expand the evaluation dataset
- Add more technical documentation
- Tune abstention thresholds using larger validation sets
- Compare multiple embedding models
- Compare alternative rerankers
- Evaluate larger generation models
- Add semantic answer evaluation
- Add LLM-as-a-judge evaluation
- Add token usage tracking
- Add structured tracing with Langfuse or OpenTelemetry
- Containerize the complete inference stack
- Add authentication and rate limiting
- Deploy the API and dashboard

## Key Takeaway

The main goal of this project is not simply to demonstrate that RAG can answer questions.

It demonstrates how to **measure and diagnose a RAG system**.

The project evaluates retrieval, reranking, generation, grounding, abstention, latency, and citations independently so that system improvements can be based on measurable evidence rather than intuition.