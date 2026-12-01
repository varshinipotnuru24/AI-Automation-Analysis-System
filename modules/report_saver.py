from pathlib import Path
from datetime import datetime


def save_report(report, task_name):
    """
    Save the generated report as a text file.

    Args:
        report (str): Generated report content.
        task_name (str): Name of the task.

    Returns:
        Path or None: Saved file path, or None if saving fails.
    """

    try:
        # Create the reports directory.
        reports_directory = Path("reports")
        reports_directory.mkdir(exist_ok=True)

        # Generate a unique filename using the current date and time.
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{task_name}_{timestamp}.txt"

        # Create the complete file path.
        file_path = reports_directory / filename

        # Write the report into the file.
        file_path.write_text(report, encoding="utf-8")

        print("\nREPORT SAVED SUCCESSFULLY!")
        print(f"Location: {file_path.resolve()}")

        return file_path

    except OSError as error:
        print("\nUnable to save the report.")
        print(f"Error: {error}")

        return None