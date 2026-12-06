import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from modules.benchmark import benchmark_prompt_task, summarize_benchmark
from modules.gemini_client import ConfigurationError, GeminiClientError


class BenchmarkTests(unittest.TestCase):

    def test_benchmark_records_latency_and_tokens(self):
        mock_prompt = MagicMock()
        mock_chain = MagicMock()
        mock_prompt.__or__.return_value = mock_chain

        response = SimpleNamespace(
            content="Structured output",
            usage_metadata={
                "input_tokens": 120,
                "output_tokens": 280,
                "total_tokens": 400,
            },
        )

        with (
            patch("modules.benchmark.initialize_model", return_value=MagicMock()),
            patch("modules.benchmark.generate_response", return_value=response),
        ):
            records = benchmark_prompt_task(
                "ecommerce",
                lambda: mock_prompt,
                runs=2,
            )

        self.assertEqual(len(records), 2)
        for record in records:
            self.assertEqual(record.task_name, "ecommerce")
            self.assertTrue(record.success)
            self.assertEqual(record.input_tokens, 120)
            self.assertEqual(record.output_tokens, 280)
            self.assertEqual(record.total_tokens, 400)
            self.assertEqual(record.output_chars, len("Structured output"))
            self.assertIsNone(record.error_message)
            self.assertGreaterEqual(record.latency_seconds, 0.0)

        summary = summarize_benchmark(records)
        self.assertEqual(summary["successful_runs"], 2)
        self.assertEqual(summary["avg_total_tokens"], 400.0)

    def test_benchmark_handles_configuration_error_cleanly(self):
        with patch(
            "modules.benchmark.initialize_model",
            side_effect=ConfigurationError("GOOGLE_API_KEY missing"),
        ):
            records = benchmark_prompt_task("medical", MagicMock(), runs=1)

        self.assertEqual(len(records), 1)
        self.assertFalse(records[0].success)
        self.assertEqual(records[0].task_name, "medical")
        self.assertEqual(records[0].error_message, "GOOGLE_API_KEY missing")
        self.assertEqual(records[0].latency_seconds, 0.0)
        self.assertIsNone(records[0].input_tokens)
        self.assertIsNone(records[0].output_tokens)
        self.assertIsNone(records[0].total_tokens)
        self.assertEqual(records[0].output_chars, 0)

    def test_benchmark_handles_api_error_per_run(self):
        mock_prompt = MagicMock()
        mock_prompt.__or__.return_value = MagicMock()

        with (
            patch("modules.benchmark.initialize_model", return_value=MagicMock()),
            patch(
                "modules.benchmark.generate_response",
                side_effect=GeminiClientError("rate limit exceeded"),
            ),
        ):
            records = benchmark_prompt_task("quantum", lambda: mock_prompt, runs=1)

        self.assertEqual(len(records), 1)
        self.assertFalse(records[0].success)
        self.assertEqual(records[0].task_name, "quantum")
        self.assertEqual(records[0].error_message, "rate limit exceeded")
        self.assertIsNone(records[0].input_tokens)
        self.assertIsNone(records[0].output_tokens)
        self.assertIsNone(records[0].total_tokens)
        self.assertEqual(records[0].output_chars, 0)
        self.assertGreaterEqual(records[0].latency_seconds, 0.0)

    def test_benchmark_handles_empty_response_text_per_run(self):
        mock_prompt = MagicMock()
        mock_prompt.__or__.return_value = MagicMock()
        empty_response = SimpleNamespace(content="   ", usage_metadata={})

        with (
            patch("modules.benchmark.initialize_model", return_value=MagicMock()),
            patch("modules.benchmark.generate_response", return_value=empty_response),
        ):
            records = benchmark_prompt_task("ecommerce", lambda: mock_prompt, runs=1)

        self.assertEqual(len(records), 1)
        self.assertFalse(records[0].success)
        self.assertEqual(records[0].task_name, "ecommerce")
        self.assertEqual(
            records[0].error_message,
            "Gemini returned no readable text.",
        )
        self.assertIsNone(records[0].input_tokens)
        self.assertIsNone(records[0].output_tokens)
        self.assertIsNone(records[0].total_tokens)
        self.assertEqual(records[0].output_chars, 0)

    def test_benchmark_rejects_non_positive_runs(self):
        with self.assertRaises(ValueError) as context:
            benchmark_prompt_task("ecommerce", MagicMock(), runs=0)
        self.assertEqual(str(context.exception), "runs must be a positive integer.")