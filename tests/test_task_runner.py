# tests/test_task_runner.py
import unittest
from io import StringIO
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from modules.gemini_client import ConfigurationError, GeminiClientError
from modules.task_runner import MAX_REPORT_SIZE_BYTES, execute_task, run_task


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

        self.assertRegex(output.getvalue(), r"(?m)^request failed$")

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

        self.assertIn(
            "Task execution failed.\n"
            "Please check the task configuration and try again.",
            output.getvalue(),
        )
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

    def test_run_task_accepts_report_exactly_at_utf8_size_limit(self):
        report_text = "é" * (MAX_REPORT_SIZE_BYTES // 2)
        self.assertEqual(len(report_text.encode("utf-8")), MAX_REPORT_SIZE_BYTES)
        response = SimpleNamespace(
            content="raw",
            usage_metadata={"total_tokens": 12},
        )
        saved_path = MagicMock()
        self.configure_task()

        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch("modules.task_runner.generate_response", return_value=response),
            patch(
                "modules.task_runner.extract_text",
                return_value=report_text,
            ),
            patch(
                "modules.task_runner.save_report",
                return_value=saved_path,
            ) as save_report,
        ):
            result = run_task(
                1,
                "sample",
                self.prompt_function,
                self.validation_function,
            )

        self.assertTrue(result.success)
        self.assertEqual(result.report_text, report_text)
        self.assertEqual(result.validation_results, [(True, "valid")])
        self.assertEqual(result.usage_metadata, {"total_tokens": 12})
        self.assertIs(result.report_path, saved_path)
        save_report.assert_called_once_with(report_text, "sample")
        self.validation_function.assert_called_once_with(report_text)

    def test_run_task_rejects_report_one_byte_over_utf8_size_limit(self):
        report_text = "é" * (MAX_REPORT_SIZE_BYTES // 2) + "a"
        self.assertEqual(len(report_text.encode("utf-8")), MAX_REPORT_SIZE_BYTES + 1)
        response = SimpleNamespace(
            content="raw",
            usage_metadata={"total_tokens": 12},
        )
        self.configure_task()

        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch("modules.task_runner.generate_response", return_value=response),
            patch(
                "modules.task_runner.extract_text",
                return_value=report_text,
            ),
            patch("modules.task_runner.save_report") as save_report,
        ):
            result = run_task(
                1,
                "sample",
                self.prompt_function,
                self.validation_function,
            )

        self.assertFalse(result.success)
        self.assertEqual(result.error_kind, "response_too_large")
        self.assertEqual(
            result.error_message,
            "Generated report exceeds the 1 MiB size limit and was not saved.",
        )
        self.assertIsNone(result.report_text)
        self.assertIsNone(result.validation_results)
        self.assertIsNone(result.usage_metadata)
        self.assertIsNone(result.report_path)
        save_report.assert_not_called()
        self.validation_function.assert_not_called()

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
        self.assertIsNone(result.report_text)
        self.assertIsNone(result.validation_results)
        self.assertIsNone(result.usage_metadata)
        self.assertIsNone(result.report_path)
        self.prompt_function.assert_not_called()

    def test_run_task_returns_safe_result_for_unexpected_initialization_failures(self):
        secret = "sensitive initialization detail"
        failures = (
            TypeError(secret),
            ValueError(secret),
            AttributeError(secret),
            RuntimeError(secret),
            OSError(secret),
            LookupError(secret),
        )

        for failure in failures:
            with self.subTest(error_type=type(failure).__name__):
                with (
                    patch(
                        "modules.task_runner.initialize_model",
                        side_effect=failure,
                    ),
                    patch(
                        "modules.task_runner.generate_response",
                    ) as generate_response,
                    patch(
                        "modules.task_runner.save_report",
                    ) as save_report,
                    self.assertLogs(
                        "modules.task_runner",
                        level="ERROR",
                    ) as captured_logs,
                ):
                    result = self.run_structured_task()

                self.assertFalse(result.success)
                self.assertEqual(result.error_kind, "unexpected")
                self.assertEqual(
                    result.error_message,
                    "Task execution failed. Please check the task "
                    "configuration and try again.",
                )
                self.assertIsNone(result.report_text)
                self.assertIsNone(result.validation_results)
                self.assertIsNone(result.usage_metadata)
                self.assertIsNone(result.report_path)
                self.assertNotIn(secret, result.error_message)
                self.assertNotIn(secret, "\n".join(captured_logs.output))
                self.prompt_function.assert_not_called()
                self.validation_function.assert_not_called()
                generate_response.assert_not_called()
                save_report.assert_not_called()

    def test_run_task_does_not_catch_base_exceptions_during_initialization(self):
        for failure in (KeyboardInterrupt(), SystemExit()):
            with (
                self.subTest(error_type=type(failure).__name__),
                patch(
                    "modules.task_runner.initialize_model",
                    side_effect=failure,
                ),
                self.assertRaises(type(failure)),
            ):
                self.run_structured_task()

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
        self.assertIsNone(result.report_text)
        self.assertIsNone(result.validation_results)
        self.assertIsNone(result.usage_metadata)
        self.assertIsNone(result.report_path)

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
        self.assertEqual(
            result.error_message,
            "Task execution failed. Please check the task configuration and try again.",
        )
        self.assertIsNone(result.report_text)
        self.assertIsNone(result.validation_results)
        self.assertIsNone(result.usage_metadata)
        self.assertIsNone(result.report_path)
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
        self.assertEqual(result.report_text, "Generated report")
        self.assertIsNone(result.report_path)
        self.assertEqual(result.validation_results, [(True, "comparison is valid")])
        self.assertIsNone(result.usage_metadata)
        self.assertIsNone(result.error_kind)
        self.assertIsNone(result.error_message)

    def test_run_task_rejects_unencodable_report_without_saving_or_validating(self):
        report_text = "Generated report with invalid character: \ud800"
        response = SimpleNamespace(content="raw", usage_metadata={"total_tokens": 12})
        self.configure_task()

        with (
            patch("modules.task_runner.initialize_model", return_value=MagicMock()),
            patch("modules.task_runner.generate_response", return_value=response),
            patch(
                "modules.task_runner.extract_text",
                return_value=report_text,
            ),
            patch("modules.task_runner.save_report") as save_report,
        ):
            result = run_task(
                1,
                "sample",
                self.prompt_function,
                self.validation_function,
            )

        self.assertFalse(result.success)
        self.assertEqual(result.error_kind, "invalid_encoding")
        self.assertEqual(
            result.error_message,
            "Generated report cannot be encoded as UTF-8 and was not saved.",
        )
        self.assertIsNone(result.report_text)
        self.assertIsNone(result.validation_results)
        self.assertIsNone(result.usage_metadata)
        self.assertIsNone(result.report_path)
        save_report.assert_not_called()
        self.validation_function.assert_not_called()

    def test_execute_task_displays_the_safe_size_limit_error(self):
        error_message = (
            "Generated report exceeds the 1 MiB size limit and was not saved."
        )
        task_result = SimpleNamespace(
            success=False,
            error_kind="response_too_large",
            error_message=error_message,
        )

        with (
            patch("modules.task_runner.run_task", return_value=task_result),
            patch("sys.stdout", new_callable=StringIO) as output,
        ):
            result = execute_task(
                1,
                "Sample task",
                "sample",
                "Sample title",
                MagicMock(),
                MagicMock(),
            )

        self.assertIs(result, task_result)
        self.assertIn(error_message, output.getvalue())