from modules.output_validator import validate_task3
from modules.task_runner import execute_task
from prompts.quantum_prompt import get_quantum_prompt

TASK_NUMBER = 3
TASK_DESCRIPTION = "Evaluate quantum computing and compare with AI across task criticalities"
REPORT_NAME = "quantum_vs_ai_automation"
REPORT_TITLE = "TASK 3: QUANTUM COMPUTING VS. AI AUTOMATION ANALYSIS"

TASK_CONFIG = {
    "task_number": TASK_NUMBER,
    "report_name": REPORT_NAME,
    "prompt_function": get_quantum_prompt,
    "validation_function": validate_task3,
}


def main() -> None:
    """Run Task 3 from the command line."""

    execute_task(
        task_number=TASK_NUMBER,
        task_description=TASK_DESCRIPTION,
        report_name=REPORT_NAME,
        report_title=REPORT_TITLE,
        prompt_function=get_quantum_prompt,
        validation_function=validate_task3,
    )


if __name__ == "__main__":
    main()