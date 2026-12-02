import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from modules import gemini_client


class GeminiClientTests(unittest.TestCase):
    def test_missing_api_key_raises_configuration_error(self):
        with patch("modules.gemini_client.load_dotenv"), patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(gemini_client.ConfigurationError):
                gemini_client.initialize_model()

    def test_valid_configuration_initializes_expected_model_and_retries(self):
        model = MagicMock()
        with patch("modules.gemini_client.load_dotenv") as load_dotenv, patch(
            "modules.gemini_client.ChatGoogleGenerativeAI", return_value=model
        ) as model_class, patch.dict(os.environ, {"GOOGLE_API_KEY": "test-key"}, clear=True):
            result = gemini_client.initialize_model()

        self.assertIs(result, model)
        load_dotenv.assert_called_once()
        self.assertFalse(load_dotenv.call_args.kwargs["override"])
        model_class.assert_called_once_with(
            model=gemini_client.MODEL_NAME,
            google_api_key="test-key",
            max_retries=gemini_client.MAX_RETRIES,
        )

    def test_existing_environment_key_is_not_overwritten(self):
        with patch("modules.gemini_client.load_dotenv") as load_dotenv, patch(
            "modules.gemini_client.ChatGoogleGenerativeAI"
        ), patch.dict(os.environ, {"GOOGLE_API_KEY": "existing-key"}, clear=True):
            gemini_client.initialize_model()
            self.assertEqual(os.environ["GOOGLE_API_KEY"], "existing-key")
            self.assertFalse(load_dotenv.call_args.kwargs["override"])

    def test_initialization_failure_is_safe_and_does_not_leak_key(self):
        secret = "do-not-expose-this-key"
        with patch("modules.gemini_client.load_dotenv"), patch(
            "modules.gemini_client.ChatGoogleGenerativeAI",
            side_effect=RuntimeError(f"401 {secret}"),
        ), patch.dict(os.environ, {"GOOGLE_API_KEY": secret}, clear=True):
            with self.assertRaises(gemini_client.GeminiClientError) as context:
                gemini_client.initialize_model()

        self.assertIn("Authentication failed", str(context.exception))
        self.assertNotIn(secret, str(context.exception))

    def test_generate_response_converts_api_failure_without_secret(self):
        chain = MagicMock()
        chain.invoke.side_effect = RuntimeError("429 secret-value")

        with self.assertRaises(gemini_client.GeminiClientError) as context:
            gemini_client.generate_response(chain, {})

        self.assertIn("rate limit", str(context.exception))
        self.assertNotIn("secret-value", str(context.exception))

    def test_extract_text_accepts_string_and_text_blocks(self):
        self.assertEqual(gemini_client.extract_text(SimpleNamespace(content=" report ")), "report")
        response = SimpleNamespace(content=["first", {"type": "text", "text": "second"}])
        self.assertEqual(gemini_client.extract_text(response), "first\nsecond")

    def test_extract_text_rejects_empty_or_unsupported_response(self):
        with self.assertRaises(ValueError):
            gemini_client.extract_text(None)
        with self.assertRaises(ValueError):
            gemini_client.extract_text(SimpleNamespace(content={"text": "report"}))
        with self.assertRaises(ValueError):
            gemini_client.extract_text(SimpleNamespace(content="   "))
