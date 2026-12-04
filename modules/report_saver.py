import logging
import re
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


def save_report(report: str, task_name: str | None) -> Path | None:
    """
    Save a generated report in the project's reports directory.

    Returns:
        Path: Location of the saved report.
        None: If saving fails.
    """

    if not isinstance(report, str):
        logger.warning("Report save skipped because report content is not a string.")
        return None

    project_directory = Path(__file__).resolve().parent.parent
    reports_directory = project_directory / "reports"

    # Sanitize the report filename.
    safe_task_name = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        task_name if isinstance(task_name, str) else "",
    ).strip("_")

    if not safe_task_name:
        safe_task_name = "report"

    # Limit filename length.
    safe_task_name = safe_task_name[:100]

    # Include microseconds to reduce filename collisions.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    try:
        reports_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        filename = f"{safe_task_name}_{timestamp}.txt"
        file_path = reports_directory / filename
        suffix = 1

        while file_path.exists():
            file_path = reports_directory / (
                f"{safe_task_name}_{timestamp}_{suffix}.txt"
            )
            suffix += 1

        # Verify that the final path remains inside the reports directory.
        resolved_reports_directory = reports_directory.resolve()
        resolved_file_path = file_path.resolve()

        if resolved_file_path.parent != resolved_reports_directory:
            logger.warning("Report save rejected due to an invalid file path.")
            return None

        file_path.write_text(
            report,
            encoding="utf-8",
        )

        print("\nREPORT SAVED SUCCESSFULLY!")
        print(f"Location: {file_path}")

        return file_path

    except OSError as error:
        logger.error(
            "Report saving failed. Exception type: %s",
            type(error).__name__,
        )

        print("\nERROR: Unable to save the report.")
        print("Check the directory permissions and available disk space.")

        return None