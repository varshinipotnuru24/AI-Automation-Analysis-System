from modules.gemini_client import (
    initialize_model,
    generate_response,
    extract_text,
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

    This function handles:
    1. Gemini initialization
    2. Prompt creation
    3. LangChain execution
    4. Response extraction
    5. Report saving
    6. Output validation
    7. Token usage display
    """

    print("\nInitializing Gemini...")

    # Initialize the language model.
    try:
        llm = initialize_model()

    except ValueError as error:
        print(f"\nConfiguration Error: {error}")
        return

    try:
        # Generate the prompt.
        prompt = prompt_function()

        # Create LangChain processing pipeline.
        chain = prompt | llm

        print(f"\nExecuting Task {task_number}: {task_description}...")
        print("=" * 60)

        # Generate AI response.
        response = generate_response(chain, {})

        # Extract readable text.
        result = extract_text(response)

        # Save the generated report.
        save_report(result, report_name)

        # Display the report.
        print(f"\n{report_title}")
        print("=" * 60)
        print(result)

        # Validate the generated output.
        validation_results = validation_function(result)
        display_validation_results(validation_results)

        # Display token usage.
        print("\nTOKEN USAGE")
        print("=" * 60)

        usage_metadata = getattr(response, "usage_metadata", None)

        if usage_metadata:
            print(usage_metadata)
        else:
            print("Token usage information is unavailable.")

    except Exception as error:
        print(f"\nTask execution failed: {error}")