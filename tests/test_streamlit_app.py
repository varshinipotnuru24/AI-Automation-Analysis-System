import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from modules.task_runner import MAX_REPORT_SIZE_BYTES
from run_task1 import TASK_CONFIG as ECOMMERCE_TASK
from run_task2 import TASK_CONFIG as MEDICAL_TASK
from run_task3 import TASK_CONFIG as QUANTUM_TASK

APP_PATH = Path(__file__).resolve().parents[1] / "streamlit_app.py"


class StreamlitAppTests(unittest.TestCase):
    def test_each_task_runs_with_its_config_and_warns_on_save_failure(self):
        task_configs = {
            "E-commerce AI Automation": ECOMMERCE_TASK,
            "Medical AI Automation": MEDICAL_TASK,
            "AI vs Quantum Computing": QUANTUM_TASK,
        }
        result = SimpleNamespace(
            success=True,
            report_text="Generated report",
            validation_results=[(True, "Structure is valid.")],
            usage_metadata=None,
            report_path=None,
            error_message=None,
        )

        for task_name, task_config in task_configs.items():
            with self.subTest(task=task_name):
                with patch(
                    "modules.task_runner.run_task",
                    return_value=result,
                ) as run_task:
                    app = AppTest.from_file(str(APP_PATH)).run(timeout=20)
                    self.assertFalse(app.exception)
                    self.assertEqual(
                        list(app.radio[0].options),
                        [
                            "Dashboard",
                            "E-commerce AI Automation",
                            "Medical AI Automation",
                            "AI vs Quantum Computing",
                        ],
                    )

                    app.radio[0].set_value(task_name).run(timeout=20)
                    app.button[0].click().run(timeout=20)

                self.assertFalse(app.exception)
                self.assertEqual(run_task.call_args.kwargs, {
                    "task_number": task_config["task_number"],
                    "report_name": task_config["report_name"],
                    "prompt_function": task_config["prompt_function"],
                    "validation_function": task_config["validation_function"],
                })
                self.assertTrue(app.warning)
                self.assertEqual(
                    app.warning[0].value,
                    "The report was generated but could not be saved. "
                    "You can still download it below.",
                )
                self.assertEqual(
                    app.get("download_button")[0].label,
                    "Download report (.txt)",
                )
                rendered_markdown = "\n".join(
                    element.value for element in app.markdown
                )
                self.assertIn(result.report_text, rendered_markdown)
                self.assertIn("Structure is valid.", rendered_markdown)

    def test_oversized_report_error_is_shown_without_rendering_report(self):
        oversized_report = "x" * (MAX_REPORT_SIZE_BYTES + 1)
        result = SimpleNamespace(
            success=False,
            report_text=oversized_report,
            validation_results=None,
            usage_metadata=None,
            report_path=None,
            error_message=(
                "Generated report exceeds the 1 MiB size limit "
                "and was not saved."
            ),
        )

        with patch("modules.task_runner.run_task", return_value=result):
            app = AppTest.from_file(str(APP_PATH)).run(timeout=20)
            app.radio[0].set_value("Medical AI Automation").run(timeout=20)
            app.button[0].click().run(timeout=20)

        self.assertFalse(app.exception)
        self.assertEqual(app.error[0].value, result.error_message)
        rendered_markdown = "\n".join(
            element.value for element in app.markdown
        )
        self.assertNotIn(oversized_report, rendered_markdown)
        self.assertNotIn(
            "Generated report",
            [element.value for element in app.subheader],
        )
        self.assertEqual(len(app.get("download_button")), 0)

    def test_task_errors_are_presented_to_the_user(self):
        result = SimpleNamespace(
            success=False,
            report_text=None,
            validation_results=None,
            usage_metadata=None,
            report_path=None,
            error_message="The request timed out. Check your internet connection.",
        )

        with patch("modules.task_runner.run_task", return_value=result):
            app = AppTest.from_file(str(APP_PATH)).run(timeout=20)
            app.radio[0].set_value("Medical AI Automation").run(timeout=20)
            app.button[0].click().run(timeout=20)

        self.assertFalse(app.exception)
        self.assertEqual(app.error[0].value, result.error_message)
