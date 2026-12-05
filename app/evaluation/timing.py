import time
from collections.abc import Callable
from typing import Any


def measure_time(
        function: Collable[..., Any],
        *args: Any,
        **kwargs: Any
) -> tuple[Any, float]:
    start = time.perf_counter()

    result = function(*args, **kwargs)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return result, elapsed_ms


async def measure_async_time(
        function,
        *args: Any,
        **kwargs: Any
) -> tuple[Any, float]:
    start = time.perf_counter()

    result = await function(*args, **kwargs)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return result, elapsed_ms
