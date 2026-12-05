import json
from fastapi import APIRouter

from pathlib import Path

router = APIRouter()

RETRIEVAL_RESULT_PATH = Path(
    "evaluation/results/retrieval_benchmark.json"
)

GENERATION_RESULT_PATH = Path(
    "evaluation/results/generation_benchmark.json"
)


@router.get("/benchmark")
async def get_benchmark():
    retrieval = json.loads(RETRIEVAL_RESULT_PATH.read_text(encoding="utf-8"))

    generation = json.loads(GENERATION_RESULT_PATH.read_text(encoding="utf-8"))

    return {
        "retrieval": retrieval,
        "generation": generation,
    }
