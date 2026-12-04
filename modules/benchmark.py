import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from modules.gemini_client import (
    ConfigurationError,
    GeminiClientError,
    extract_text,
    generate_response,
    initialize_model,
)


@dataclass(frozen=True)
class BenchmarkRecord:
    """Performance and token metrics for a single task benchmark run."""

    task_name: str
    success: bool
    latency_seconds: float
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None
    output_chars: int = 0
    error_message: str | None = None


def _read_int_field(source: Any, key: str) -> int | None:
    """Safely read a non-boolean integer field from a mapping or object."""

    if isinstance(source, dict):
        value = source.get(key)
    else:
        value = getattr(source, key, None)

    if isinstance(value, bool) or not isinstance(value, int):
        return None

    return value


def _extract_token_counts(
    usage_metadata: Any,
) -> tuple[int | None, int | None, int | None]:
    """Safely extract input, output, and total tokens from LangChain usage metadata."""

    if usage_metadata is None:
        return None, None, None

    if not isinstance(usage_metadata, dict) and not hasattr(usage_metadata, "total_tokens"):
        return None, None, None

    input_tokens = _read_int_field(usage_metadata, "input_tokens")
    output_tokens = _read_int_field(usage_metadata, "output_tokens")
    total_tokens = _read_int_field(usage_metadata, "total_tokens")

    if total_tokens is None and input_tokens is not None and output_tokens is not None:
        total_tokens = input_tokens + output_tokens

    return input_tokens, output_tokens, total_tokens


def benchmark_prompt_task(
    task_name: str,
    prompt_function: Callable[[], Any],
    runs: int = 1,
) -> list[BenchmarkRecord]:
    """Measure wall-clock latency and token usage across one or more runs."""

    if isinstance(runs, bool) or not isinstance(runs, int) or runs < 1:
        raise ValueError("runs must be a positive integer.")

    records: list[BenchmarkRecord] = []

    try:
        llm = initialize_model()
        prompt = prompt_function()
        chain = prompt | llm
    except (ConfigurationError, GeminiClientError) as error:
        return [
            BenchmarkRecord(
                task_name=task_name,
                success=False,
                latency_seconds=0.0,
                error_message=str(error),
            )
        ]

    for _ in range(runs):
        start_time = time.perf_counter()
        try:
            response = generate_response(chain, {})
            text = extract_text(response)
            elapsed = max(0.0, time.perf_counter() - start_time)
            usage = getattr(response, "usage_metadata", None)
            in_tok, out_tok, tot_tok = _extract_token_counts(usage)

            records.append(
                BenchmarkRecord(
                    task_name=task_name,
                    success=True,
                    latency_seconds=round(elapsed, 4),
                    input_tokens=in_tok,
                    output_tokens=out_tok,
                    total_tokens=tot_tok,
                    output_chars=len(text),
                )
            )
        except (GeminiClientError, ValueError, TypeError) as error:
            elapsed = max(0.0, time.perf_counter() - start_time)
            records.append(
                BenchmarkRecord(
                    task_name=task_name,
                    success=False,
                    latency_seconds=round(elapsed, 4),
                    error_message=str(error),
                )
            )

    return records


def summarize_benchmark(records: Sequence[BenchmarkRecord]) -> dict[str, Any]:
    """Compute aggregate latency and token averages for successful runs."""

    successful = [r for r in records if r.success]
    latencies = [r.latency_seconds for r in records]
    avg_latency = round(sum(latencies) / len(latencies), 4) if latencies else 0.0

    totals = [r.total_tokens for r in successful if r.total_tokens is not None]
    avg_tokens = round(sum(totals) / len(totals), 2) if totals else None

    return {
        "total_runs": len(records),
        "successful_runs": len(successful),
        "avg_latency_seconds": avg_latency,
        "avg_total_tokens": avg_tokens,
    }