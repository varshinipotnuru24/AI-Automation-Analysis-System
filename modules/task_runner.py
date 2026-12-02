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
    task_number,
    task_description,
    report_name,
    report_title,
    prompt_function,
    validation_function
):
    """
    Execute an AI analysis task using Gemini and LangChain.

    Handles model initialization, prompt creation, execution,
    response extraction, report saving, output validation,
    and token usage display.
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

        save_report(result, report_name)

        print(f"\n{report_title}")
        print("=" * 60)
        print(result)

        print("\nOUTPUT VALIDATION")
        print("=" * 60)

        validation_results = validation_function(result)
        display_validation_results(validation_results)

        print("\nTOKEN USAGE")
        print("=" * 60)

        usage_metadata = getattr(response, "usage_metadata", None)

        if usage_metadata:
            print(usage_metadata)
        else:
            print("Token usage information is unavailable.")

    except GeminiClientError as error:
        print(f"\n{error}")

    except Exception as error:
        print("\nTask execution failed.")
        print(f"Error type: {type(error).__name__}")
        print("Please check the task configuration and try again.")