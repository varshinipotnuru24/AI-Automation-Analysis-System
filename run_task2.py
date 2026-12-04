from modules.output_validator import validate_task2
from modules.task_runner import execute_task
from prompts.medical_prompt import get_medical_prompt

TASK_CONFIG = {
    "task_number": 2,
    "task_description": "Medical AI Automation",
    "report_name": "medical",
    "report_title": "TASK 2: HIGH-CRITICALITY MEDICAL AI AUTOMATION",
    "prompt_function": get_medical_prompt,
    "validation_function": validate_task2,
}


def run_medical_task():
    """
    Execute the medical AI automation analysis task.
    """
    return execute_task(**TASK_CONFIG)


if __name__ == "__main__":
    run_medical_task()
