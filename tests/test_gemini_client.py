import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from modules import gemini_client


class GeminiClientTests(unittest.TestCase):

    def test_missing_api_key_raises_configuration_error(self):
        with (
            patch("modules.gemini_client.load_dotenv"),
            patch.dict(os.environ, {}, clear=True),
            self.assertRaises(gemini_client.ConfigurationError),
        ):
            gemini_client.initialize_model()

    def test_empty_api_key_raises_configuration_error(self):
        with (
            patch("modules.gemini_client.load_dotenv"),
            patch.dict(os.environ, {"GOOGLE_API_KEY": "   "}, clear=True),
            self.assertRaises(gemini_client.ConfigurationError),
        ):
            gemini_client.initialize_model()

    def test_valid_configuration_initializes_expected_model_and_retries(self):
        model = MagicMock()

        with (
            patch("modules.gemini_client.load_dotenv") as load_dotenv,
            patch(
                "modules.gemini_client.ChatGoogleGenerativeAI",
                return_value=model,
            ) as model_class,
            patch.dict(
                os.environ,
                {"GOOGLE_API_KEY": "test-key"},
                clear=True,
            ),
        ):
            result = gemini_client.initialize_model()

        self.assertIs(result, model)
        load_dotenv.assert_called_once()
        self.assertFalse(load_dotenv.call_args.kwargs["override"])

        model_class.assert_called_once_with(
            model=gemini_client.MODEL_NAME,
            google_api_key="test-key",
            max_retries=gemini_client.MAX_RETRIES,
            request_timeout=gemini_client.REQUEST_TIMEOUT_SECONDS,
        )

    def test_existing_environment_key_is_not_overwritten(self):
        with (
            patch("modules.gemini_client.load_dotenv") as load_dotenv,
            patch("modules.gemini_client.ChatGoogleGenerativeAI"),
            patch.dict(
                os.environ,
                {"GOOGLE_API_KEY": "existing-key"},
                clear=True,
            ),
        ):
            gemini_client.initialize_model()

            self.assertEqual(
                os.environ["GOOGLE_API_KEY"],
                "existing-key",
            )
            self.assertFalse(load_dotenv.call_args.kwargs["override"])

    def test_initialization_failure_is_safe_and_does_not_leak_key(self):
        secret = "do-not-expose-this-key"

        with (
            patch("modules.gemini_client.load_dotenv"),
            patch(
                "modules.gemini_client.ChatGoogleGenerativeAI",
                side_effect=RuntimeError(f"401 {secret}"),
            ),
            patch.dict(
                os.environ,
                {"GOOGLE_API_KEY": secret},
                clear=True,
            ),self.assertLogs(
            "modules.gemini_client",
            level="ERROR",
        ) as captured_logs, self.assertRaises(
            gemini_client.GeminiClientError
        ) as context
        ):
            gemini_client.initialize_model()

        self.assertIn("Authentication failed", str(context.exception))
        self.assertNotIn(secret, str(context.exception))
        self.assertNotIn(secret, "\n".join(captured_logs.output))

    def test_generate_response_converts_api_failure_without_secret(self):
        secret = "secret-value"
        chain = MagicMock()
        chain.invoke.side_effect = RuntimeError(f"429 {secret}")

        with (
            self.assertLogs(
                "modules.gemini_client",
                level="ERROR",
            ) as captured_logs,
            self.assertRaises(gemini_client.GeminiClientError) as context,
        ):
            gemini_client.generate_response(chain, {})

        self.assertIn("rate limit", str(context.exception))
        self.assertNotIn(secret, str(context.exception))
        self.assertNotIn(secret, "\n".join(captured_logs.output))

    def test_generate_response_successfully_invokes_chain(self):
        chain = MagicMock()
        expected_response = SimpleNamespace(content="Generated report")
        chain.invoke.return_value = expected_response

        inputs = {"topic": "AI automation"}

        result = gemini_client.generate_response(chain, inputs)

        self.assertIs(result, expected_response)
        chain.invoke.assert_called_once_with(inputs)

    def test_status_code_extraction_from_status_code_attribute(self):
        error = SimpleNamespace(status_code=429)

        self.assertEqual(gemini_client.get_status_code(error), 429)

    def test_timeout_errors_are_classified_as_request_timeouts(self):
        error = TimeoutError("request exceeded configured timeout")

        self.assertEqual(gemini_client.get_status_code(error), 408)
        self.assertIn("timed out", gemini_client.get_friendly_error_message(error))

    def test_status_code_extraction_from_code_attribute(self):
        error = SimpleNamespace(code="503")

        self.assertEqual(gemini_client.get_status_code(error), 503)

    def test_status_code_extraction_from_enum_like_value(self):
        error = SimpleNamespace(
            status_code=SimpleNamespace(value=401)
        )

        self.assertEqual(gemini_client.get_status_code(error), 401)

    def test_status_code_extraction_from_error_message(self):
        error = RuntimeError("Request failed with HTTP 504")

        self.assertEqual(gemini_client.get_status_code(error), 504)

    def test_unknown_status_code_returns_none(self):
        error = RuntimeError("Unexpected server response")

        self.assertIsNone(gemini_client.get_status_code(error))

    def test_unknown_error_returns_safe_friendly_message(self):
        error = RuntimeError("Internal technical details")

        message = gemini_client.get_friendly_error_message(error)

        self.assertEqual(
            message,
            "An unexpected Gemini or network error occurred.",
        )
        self.assertNotIn("Internal technical details", message)

    def test_extract_text_accepts_string_and_text_blocks(self):
        self.assertEqual(
            gemini_client.extract_text(
                SimpleNamespace(content=" report ")
            ),
            "report",
        )

        response = SimpleNamespace(
            content=[
                "first",
                {"type": "text", "text": "second"},
            ]
        )

        self.assertEqual(
            gemini_client.extract_text(response),
            "first\nsecond",
        )

    def test_extract_text_ignores_non_text_blocks(self):
        response = SimpleNamespace(
            content=[
                {"type": "image", "data": "image-data"},
                {"type": "text", "text": "Valid text"},
            ]
        )

        self.assertEqual(
            gemini_client.extract_text(response),
            "Valid text",
        )

    def test_extract_text_rejects_empty_responses(self):
        invalid_responses = [
            None,
            SimpleNamespace(content="   "),
            SimpleNamespace(content=[]),
        ]

        for response in invalid_responses:
            with (
                self.subTest(response=response),
                self.assertRaises(ValueError),
            ):
                gemini_client.extract_text(response)

    def test_extract_text_rejects_unsupported_response_type(self):
        response = SimpleNamespace(content={"text": "report"})

        with self.assertRaises(TypeError):
            gemini_client.extract_text(response)