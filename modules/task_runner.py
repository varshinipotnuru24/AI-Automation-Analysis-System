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


def execute_task(
    task_number: int,
    task_description: str,
    report_name: str,
    report_title: str,
    prompt_function: Callable[[], Any],
    validation_function: Callable[[str], Any]
) -> None:
    """
    Execute an AI analysis task using Gemini and LangChain.

    Handles model initialization, prompt creation, execution,
    response extraction, report saving and output validation.
    """

    print("\nInitializing Gemini...")

    try:
        llm = initialize_model()

    except ConfigurationError as error:
        print(f"\nConfiguration Error: {error}")
        return

    except GeminiClientError as error:
        print(f"\n{error}")
        return

    try:
        prompt = prompt_function()
        chain = prompt | llm

        print(
            f"\nExecuting Task {task_number}: "
            f"{task_description}..."
        )

        print("=" * 60)

        response = generate_response(chain, {})
        result = extract_text(response)

        # Save the report and check whether saving succeeded.
        report_path = save_report(result, report_name)

        if report_path is None:
            print(
                "\nWARNING: The report could not be saved. "
                "The generated result will still be displayed."
            )

        print(f"\n{report_title}")
        print("=" * 60)
        print(result)

        print("\nOUTPUT VALIDATION")
        print("=" * 60)

        validation_results = validation_function(result)
        display_validation_results(validation_results)

        print("\nTOKEN USAGE")
        print("=" * 60)

        usage_metadata = getattr(
            response,
            "usage_metadata",
            None
        )

        if usage_metadata:
            print(usage_metadata)
        else:
            print("Token usage information is unavailable.")

    except GeminiClientError as error:
        print(f"\n{error}")

    except Exception as error:
        print("\nTask execution failed.")
        print(f"Error type: {type(error).__name__}")
        print(
            "Please check the task configuration "
            "and try again."
        )
