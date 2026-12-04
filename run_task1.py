from modules.output_validator import validate_task1
from modules.task_runner import execute_task
from prompts.ecommerce_prompt import get_ecommerce_prompt

TASK_NUMBER = 1
TASK_DESCRIPTION = "Evaluate AI automation for medium-criticality e-commerce tasks"
REPORT_NAME = "ecommerce_ai_automation"
REPORT_TITLE = "TASK 1: E-COMMERCE AI AUTOMATION ANALYSIS"

TASK_CONFIG = {
    "task_number": TASK_NUMBER,
    "report_name": REPORT_NAME,
    "prompt_function": get_ecommerce_prompt,
    "validation_function": validate_task1,
}


def main() -> None:
    """Run Task 1 from the command line."""

    execute_task(
        task_number=TASK_NUMBER,
        task_description=TASK_DESCRIPTION,
        report_name=REPORT_NAME,
        report_title=REPORT_TITLE,
        prompt_function=get_ecommerce_prompt,
        validation_function=validate_task1,
    )


if __name__ == "__main__":
    main()