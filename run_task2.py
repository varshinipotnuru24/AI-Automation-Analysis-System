from modules.report_saver import save_report
from modules.output_validator import validate_task2, display_validation_results
from prompts.medical_prompt import get_medical_prompt
from modules.gemini_client import (
    initialize_model,
    generate_response,
    extract_text,
)


def run_medical_task():
    try:
        print("\nInitializing Gemini...")
        llm = initialize_model()

        prompt = get_medical_prompt()
        chain = prompt | llm

        print("\nExecuting Task 2: Medical AI Automation...")
        print("=" * 60)

        response = generate_response(chain, {})
        result = extract_text(response)

        # Save the generated medical report.
        save_report(result, "medical")

        # Validate the output.
        validation_results = validate_task2(result)
        display_validation_results(validation_results)

        print("\nTASK 2: HIGH-CRITICALITY MEDICAL AI AUTOMATION")
        print("=" * 60)
        print(result)

        print("\nTOKEN USAGE")
        print("=" * 60)
        print(response.usage_metadata)

    except ValueError as error:
        print(f"\nConfiguration Error: {error}")

    except Exception as error:
        print(f"\nTask execution failed: {error}")


if __name__ == "__main__":
    run_medical_task()