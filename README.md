# Production RAG with Benchmarking

## Problem

Developers often need to search across large amounts of technical documentation to find accurate answers.

Traditional keyword search may fail when the user's wording is different from the documentation, while LLMs can generate incorrect answers if they do not have reliable context.

This project will build a production-grade Retrieval-Augmented Generation system for technical documentation that retrieves relevant information and generates grounded answers with source citations.

## Goal

The goal of this project is not only to build a working RAG application, but also to measure and improve its retrieval and generation quality.

The system will compare multiple retrieval strategies and evaluate which configuration provides the best balance between accuracy, faithfulness, latency, and cost.

## Initial Architecture

Documents
→ Cleaning
→ Chunking
→ Embeddings
→ Vector Database
→ Retrieval
→ Reranking
→ Context Construction
→ LLM
→ Answer with Citations

The backend API will be implemented using FastAPI.

PostgreSQL and pgvector will be used for document storage and vector search.

## Evaluation Strategy

### Retrieval Evaluation

- Recall@K
- Precision@K
- Mean Reciprocal Rank (MRR)

### Generation Evaluation

- Faithfulness
- Answer correctness
- Answer relevance

### System Evaluation

- Response latency
- Token usage
- LLM cost