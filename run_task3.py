from modules.report_saver import save_report
from modules.output_validator import (
    validate_task3,
    display_validation_results
)
from prompts.quantum_prompt import get_quantum_prompt
from modules.gemini_client import (
    initialize_model,
    generate_response,
    extract_text,
)


def run_quantum_task():
    try:
        print("\nInitializing Gemini...")
        llm = initialize_model()

        prompt = get_quantum_prompt()
        chain = prompt | llm

        print("\nExecuting Task 3: AI vs Quantum Computing...")
        print("=" * 60)

        response = generate_response(chain, {})
        result = extract_text(response)

        # Save the generated quantum computing report.
        save_report(result, "quantum")

        # Validate the output.
        validation_results = validate_task3(result)
        display_validation_results(validation_results)

        print("\nTASK 3: AI VS QUANTUM COMPUTING ANALYSIS")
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
    run_quantum_task()