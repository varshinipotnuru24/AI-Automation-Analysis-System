# tests/test_task_runner.py
import unittest
from io import StringIO
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from modules.gemini_client import ConfigurationError, GeminiClientError
from modules.task_runner import execute_task, run_task


class TaskRunnerTests(unittest.TestCase):
    def configure_task(self):
        self.prompt = MagicMock()
        self.chain = MagicMock()
        self.prompt.__or__.return_value = self.chain
        self.prompt_function = MagicMock(return_value=self.prompt)
        self.validation_function = MagicMock(return_value=[(True, "valid")])

    def execute(self):
        self.configure_task()
        return execute_task(
            1,
            "Sample task",
            "sample",
            "Sample title",
            self.prompt_function,
            self.validation_function,
        )

    def run_structured_task(self):
        self.configure_task()
        return run_task(
            1,
            "sample",
            self.prompt_function,
            self.validation_function,
        )

    def test_successful_execution_builds_chain_validates_saves_and_displays_usage(self):
        response = SimpleNamespace(content="raw", usage_metadata={"total_tokens": 12})
        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()) as initialize,
            patch("modules.task_runner.generate_response", return_value=response) as generate,
            patch("modules.task_runner.extract_text", return_value="Generated report"),
            patch("modules.task_runner.save_report", return_value=MagicMock()) as save,
            patch("modules.task_runner.display_validation_results") as display,
            patch("sys.stdout", new_callable=StringIO) as output,
        ):
            self.execute()

        initialize.assert_called_once()
        self.prompt.__or__.assert_called_once()
        generate.assert_called_once_with(self.chain, {})
        save.assert_called_once_with("Generated report", "sample")
        self.validation_function.assert_called_once_with("Generated report")
        display.assert_called_once()
        self.assertIn("{'total_tokens': 12}", output.getvalue())

    def test_configuration_error_stops_before_prompt_execution(self):
        with (
            patch(
                "modules.task_runner.initialize_model",
                side_effect=ConfigurationError("missing key"),
            ),
            patch("sys.stdout", new_callable=StringIO) as output,
        ):
            self.execute()

        self.prompt_function.assert_not_called()
        self.assertIn("Configuration Error: missing key", output.getvalue())

    def test_gemini_api_error_is_handled_safely(self):
        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch(
                "modules.task_runner.generate_response",
                side_effect=GeminiClientError("request failed"),
            ),
            patch("sys.stdout", new_callable=StringIO) as output,
        ):
            self.execute()

        self.assertIn("request failed", output.getvalue())

    def test_unexpected_or_invalid_response_is_handled_safely(self):
        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch(
                "modules.task_runner.generate_response",
                return_value=SimpleNamespace(content=None),
            ),
            patch("modules.task_runner.extract_text", side_effect=ValueError("empty")),
            patch("sys.stdout", new_callable=StringIO) as output,
        ):
            self.execute()

        self.assertIn("Task execution failed.", output.getvalue())
        self.validation_function.assert_not_called()

    def test_save_failure_warns_but_still_displays_and_validates(self):
        response = SimpleNamespace(content="raw", usage_metadata=None)
        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch("modules.task_runner.generate_response", return_value=response),
            patch("modules.task_runner.extract_text", return_value="Generated report"),
            patch("modules.task_runner.save_report", return_value=None),
            patch("modules.task_runner.display_validation_results") as display,
            patch("sys.stdout", new_callable=StringIO) as output,
        ):
            self.execute()

        self.validation_function.assert_called_once_with("Generated report")
        display.assert_called_once()
        self.assertIn("WARNING: The report could not be saved", output.getvalue())
        self.assertIn("Token usage information is unavailable.", output.getvalue())

    def test_run_task_returns_structured_success_result(self):
        response = SimpleNamespace(content="raw", usage_metadata={"total_tokens": 12})
        saved_path = MagicMock()
        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch("modules.task_runner.generate_response", return_value=response),
            patch("modules.task_runner.extract_text", return_value="Generated report"),
            patch("modules.task_runner.save_report", return_value=saved_path),
        ):
            result = self.run_structured_task()

        self.assertTrue(result.success)
        self.assertEqual(result.report_text, "Generated report")
        self.assertEqual(result.validation_results, [(True, "valid")])
        self.assertEqual(result.usage_metadata, {"total_tokens": 12})
        self.assertIs(result.report_path, saved_path)
        self.assertIsNone(result.error_message)

    def test_run_task_returns_configuration_failure_without_running_prompt(self):
        self.configure_task()
        with patch(
            "modules.task_runner.initialize_model",
            side_effect=ConfigurationError("missing key"),
        ):
            result = run_task(
                1,
                "sample",
                self.prompt_function,
                self.validation_function,
            )

        self.assertFalse(result.success)
        self.assertEqual(result.error_kind, "configuration")
        self.assertEqual(result.error_message, "missing key")
        self.prompt_function.assert_not_called()

    def test_run_task_returns_safe_gemini_failure(self):
        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch(
                "modules.task_runner.generate_response",
                side_effect=GeminiClientError("request failed"),
            ),
        ):
            result = self.run_structured_task()

        self.assertFalse(result.success)
        self.assertEqual(result.error_kind, "gemini")
        self.assertEqual(result.error_message, "request failed")

    def test_run_task_returns_safe_unexpected_failure(self):
        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch(
                "modules.task_runner.generate_response",
                return_value=SimpleNamespace(content=None),
            ),
            patch("modules.task_runner.extract_text", side_effect=ValueError("internal detail")),
        ):
            result = self.run_structured_task()

        self.assertFalse(result.success)
        self.assertEqual(result.error_kind, "unexpected")
        self.assertNotIn("internal detail", result.error_message)
        self.validation_function.assert_not_called()

    def test_run_task_keeps_report_when_saving_fails_and_normalizes_validation(self):
        response = SimpleNamespace(content="raw", usage_metadata=None)
        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch("modules.task_runner.generate_response", return_value=response),
            patch("modules.task_runner.extract_text", return_value="Generated report"),
            patch("modules.task_runner.save_report", return_value=None),
        ):
            self.configure_task()
            self.validation_function.return_value = (True, "comparison is valid")
            result = run_task(
                3,
                "sample",
                self.prompt_function,
                self.validation_function,
            )

        self.assertTrue(result.success)
        self.assertIsNone(result.report_path)
        self.assertEqual(result.validation_results, [(True, "comparison is valid")])