from modules.report_saver import save_report
from modules.output_validator import (
    validate_task1,
    display_validation_results,
)
from prompts.ecommerce_prompt import get_ecommerce_prompt

from modules.gemini_client import (
    initialize_model,
    generate_response,
    extract_text,
)


def run_ecommerce_task():

    try:
        print("\nInitializing Gemini...")

        # Initialize Gemini
        llm = initialize_model()

        # Load e-commerce prompt template
        prompt = get_ecommerce_prompt()

        # Create LangChain processing chain
        chain = prompt | llm

        print("\nExecuting Task 1: E-commerce Automation...")
        print("=" * 60)

        # Execute the chain
        response = generate_response(chain, {})

        # Extract readable response
        result = extract_text(response)
        # Save the generated report.
        save_report(result, "ecommerce")

        print("\nTASK 1: E-COMMERCE AUTOMATION ANALYSIS")
        print("=" * 60)

        print(result)

        # Validate the output
        validation_results = validate_task1(result)
        display_validation_results(validation_results)

        # Display token usage
        print("\nTOKEN USAGE")
        print("=" * 60)

        print(response.usage_metadata)

    except ValueError as error:
        print(f"\nConfiguration Error: {error}")

    except Exception as error:
        print(f"\nTask execution failed: {error}")


if __name__ == "__main__":
    run_ecommerce_task()