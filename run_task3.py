from modules.task_runner import execute_task
from modules.output_validator import validate_task3
from prompts.quantum_prompt import get_quantum_prompt


def run_quantum_task():
    """
    Execute the AI vs Quantum Computing analysis task.
    """
    execute_task(
        task_number=3,
        task_description="AI vs Quantum Computing",
        report_name="quantum",
        report_title="TASK 3: AI VS QUANTUM COMPUTING ANALYSIS",
        prompt_function=get_quantum_prompt,
        validation_function=validate_task3
    )


if __name__ == "__main__":
    run_quantum_task()