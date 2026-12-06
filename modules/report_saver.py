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
    intended_reports_directory = project_directory / "reports"
    reports_directory = intended_reports_directory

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

        try:
            resolved_reports_directory = reports_directory.resolve(strict=True)
        except (OSError, RuntimeError) as error:
            logger.warning(
                "Report save rejected because the reports directory "
                "could not be resolved. Exception type: %s",
                type(error).__name__,
            )
            return None

        if resolved_reports_directory != intended_reports_directory:
            logger.warning(
                "Report save rejected because the reports directory "
                "does not resolve to the intended reports directory."
            )
            return None

        suffix = 0
        while True:
            suffix_part = f"_{suffix}" if suffix else ""
            filename = f"{safe_task_name}_{timestamp}{suffix_part}.txt"
            file_path = reports_directory / filename

            try:
                report_file = file_path.open("x", encoding="utf-8")
            except FileExistsError:
                suffix += 1
                continue

            try:
                with report_file:
                    report_file.write(report)
            except (OSError, UnicodeError):
                try:
                    file_path.unlink()
                except FileNotFoundError:
                    pass
                except OSError as cleanup_error:
                    logger.error(
                        "Partial report cleanup failed. Exception type: %s",
                        type(cleanup_error).__name__,
                    )
                raise

            break

        print("\nREPORT SAVED SUCCESSFULLY!")
        print(f"Location: {file_path}")

        return file_path

    except (OSError, UnicodeError) as error:
        logger.error(
            "Report saving failed. Exception type: %s",
            type(error).__name__,
        )

        print("\nERROR: Unable to save the report.")
        print("Check the directory permissions and available disk space.")

        return None