from modules.output_validator import validate_task2
from modules.task_runner import execute_task
from prompts.medical_prompt import get_medical_prompt

TASK_NUMBER = 2
TASK_DESCRIPTION = "Evaluate AI automation for high-criticality medical tasks"
REPORT_NAME = "medical_ai_automation"
REPORT_TITLE = "TASK 2: MEDICAL AI AUTOMATION ANALYSIS"

TASK_CONFIG = {
    "task_number": TASK_NUMBER,
    "report_name": REPORT_NAME,
    "prompt_function": get_medical_prompt,
    "validation_function": validate_task2,
}


def main() -> None:
    """Run Task 2 from the command line."""

    execute_task(
        task_number=TASK_NUMBER,
        task_description=TASK_DESCRIPTION,
        report_name=REPORT_NAME,
        report_title=REPORT_TITLE,
        prompt_function=get_medical_prompt,
        validation_function=validate_task2,
    )


if __name__ == "__main__":
    main()