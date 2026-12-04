import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from modules.gemini_client import (
    initialize_model,
    generate_response,
    extract_text,
    ConfigurationError,
    GeminiClientError,
)

from modules.report_saver import save_report
from modules.output_validator import display_validation_results


logger = logging.getLogger(__name__)


@dataclass
class TaskResult:
    """Structured outcome of one analysis-task execution."""

    success: bool
    report_text: str | None = None
    validation_results: list[tuple[bool, str]] | None = None
    usage_metadata: Any = None
    report_path: Path | None = None
    error_message: str | None = None
    error_kind: str | None = None


def run_task(
    task_number: int,
    task_description: str,
    report_name: str,
    report_title: str,
    prompt_function: Callable[[], Any],
    validation_function: Callable[[str], Any],
) -> TaskResult:
    """
    Execute an AI analysis task and return a UI-friendly result.

    This function contains no presentation-specific logic, so it can be used
    by the command-line application and the Streamlit interface.
    """

    try:
        llm = initialize_model()

    except ConfigurationError as error:
        return TaskResult(
            success=False,
            error_message=str(error),
            error_kind="configuration",
        )

    except GeminiClientError as error:
        return TaskResult(
            success=False,
            error_message=str(error),
            error_kind="gemini",
        )

    try:
        prompt = prompt_function()
        chain = prompt | llm

        response = generate_response(chain, {})
        result = extract_text(response)

        report_path = save_report(result, report_name)
        validation_results = validation_function(result)

        usage_metadata = getattr(
            response,
            "usage_metadata",
            None,
        )

        if isinstance(validation_results, tuple):
            validation_results = [validation_results]

        return TaskResult(
            success=True,
            report_text=result,
            validation_results=validation_results,
            usage_metadata=usage_metadata,
            report_path=report_path,
        )

    except GeminiClientError as error:
        return TaskResult(
            success=False,
            error_message=str(error),
            error_kind="gemini",
        )

    except Exception as error:
        logger.error(
            "Unexpected task execution failure. "
            "Task number: %s, Exception type: %s",
            task_number,
            type(error).__name__,
        )

        return TaskResult(
            success=False,
            error_message=(
                "Task execution failed. Please check the task "
                "configuration and try again."
            ),
            error_kind="unexpected",
        )


def execute_task(
    task_number: int,
    task_description: str,
    report_name: str,
    report_title: str,
    prompt_function: Callable[[], Any],
    validation_function: Callable[[str], Any],
) -> TaskResult:
    """Execute a task using the original command-line presentation."""

    print("\nInitializing Gemini...")

    task_result = run_task(
        task_number=task_number,
        task_description=task_description,
        report_name=report_name,
        report_title=report_title,
        prompt_function=prompt_function,
        validation_function=validation_function,
    )

    if not task_result.success:
        if task_result.error_kind == "configuration":
            print(f"\nConfiguration Error: {task_result.error_message}")

        elif task_result.error_kind == "gemini":
            print(f"\n{task_result.error_message}")

        else:
            print("\nTask execution failed.")
            print("Please check the task configuration and try again.")

        return task_result

    print(f"\nExecuting Task {task_number}: {task_description}...")
    print("=" * 60)

    if task_result.report_path is None:
        print(
            "\nWARNING: The report could not be saved. "
            "The generated result will still be displayed."
        )

    print(f"\n{report_title}")
    print("=" * 60)
    print(task_result.report_text)

    print("\nOUTPUT VALIDATION")
    print("=" * 60)

    display_validation_results(task_result.validation_results or [])

    print("\nTOKEN USAGE")
    print("=" * 60)

    if task_result.usage_metadata:
        print(task_result.usage_metadata)
    else:
        print("Token usage information is unavailable.")

    return task_result