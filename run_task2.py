from modules.task_runner import execute_task
from modules.output_validator import validate_task2
from prompts.medical_prompt import get_medical_prompt


def run_medical_task():
    """
    Execute the medical AI automation analysis task.
    """
    execute_task(
        task_number=2,
        task_description="Medical AI Automation",
        report_name="medical",
        report_title="TASK 2: HIGH-CRITICALITY MEDICAL AI AUTOMATION",
        prompt_function=get_medical_prompt,
        validation_function=validate_task2
    )


if __name__ == "__main__":
    run_medical_task()