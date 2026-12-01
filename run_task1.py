from modules.task_runner import execute_task
from modules.output_validator import validate_task1
from prompts.ecommerce_prompt import get_ecommerce_prompt


def run_ecommerce_task():
    """
    Execute the e-commerce automation analysis task.
    """
    execute_task(
        task_number=1,
        task_description="E-commerce Automation",
        report_name="ecommerce",
        report_title="TASK 1: E-COMMERCE AUTOMATION ANALYSIS",
        prompt_function=get_ecommerce_prompt,
        validation_function=validate_task1
    )


if __name__ == "__main__":
    run_ecommerce_task()