from modules.output_validator import validate_task3
from modules.task_runner import execute_task
from prompts.quantum_prompt import get_quantum_prompt

TASK_CONFIG = {
    "task_number": 3,
    "task_description": "AI vs Quantum Computing",
    "report_name": "quantum",
    "report_title": "TASK 3: AI VS QUANTUM COMPUTING ANALYSIS",
    "prompt_function": get_quantum_prompt,
    "validation_function": validate_task3,
}


def run_quantum_task():
    """
    Execute the AI vs Quantum Computing analysis task.
    """
    return execute_task(**TASK_CONFIG)


if __name__ == "__main__":
    run_quantum_task()
