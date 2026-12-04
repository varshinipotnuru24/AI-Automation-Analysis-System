import logging
import os
import re
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


# Application configuration
MODEL_NAME = "gemini-3.5-flash-lite"
MAX_RETRIES = 5

logger = logging.getLogger(__name__)


class ConfigurationError(Exception):
    """Raised when application configuration is invalid."""


class GeminiClientError(Exception):
    """Raised when Gemini initialization or execution fails."""


def get_status_code(error: Exception) -> int | None:
    """Extract an HTTP status code from an exception."""

    status_code = getattr(error, "status_code", None)

    if status_code is None:
        status_code = getattr(error, "code", None)

    if hasattr(status_code, "value"):
        status_code = status_code.value

    if isinstance(status_code, str) and status_code.isdigit():
        status_code = int(status_code)

    if isinstance(status_code, int):
        return status_code

    match = re.search(
        r"\b(400|401|403|408|429|500|502|503|504)\b",
        str(error),
    )

    return int(match.group(1)) if match else None


def get_friendly_error_message(error: Exception) -> str:
    """Convert technical errors into user-friendly messages."""

    status_code = get_status_code(error)

    error_messages = {
        400: "Invalid API request. Check model configuration.",
        401: "Authentication failed. Check your Gemini API key.",
        403: "Access denied. Check API permissions.",
        408: "Request timed out. Check your internet connection.",
        429: "API rate limit or quota exceeded. Try again later.",
        500: "Gemini server error. Please try again later.",
        502: "Gemini service is temporarily unavailable.",
        503: "Gemini service is temporarily unavailable.",
        504: "Request timed out. Please try again later.",
    }

    return error_messages.get(
        status_code,
        "An unexpected Gemini or network error occurred.",
    )


def initialize_model() -> ChatGoogleGenerativeAI:
    """
    Initialize the Gemini language model securely.

    Raises:
        ConfigurationError: If the API key is missing.
        GeminiClientError: If model initialization fails.
    """

    project_directory = Path(__file__).resolve().parent.parent
    env_path = project_directory / ".env"

    # Preserve existing system environment variables.
    load_dotenv(
        dotenv_path=env_path,
        override=False,
    )

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key or not api_key.strip():
        raise ConfigurationError(
            "GOOGLE_API_KEY is missing or empty. "
            "Check your .env configuration."
        )

    try:
        return ChatGoogleGenerativeAI(
            model=MODEL_NAME,
            google_api_key=api_key.strip(),
            max_retries=MAX_RETRIES,
        )

    except Exception as error:
        logger.error(
            "Gemini initialization failed. "
            "Exception type: %s, Status code: %s",
            type(error).__name__,
            get_status_code(error),
        )

        message = get_friendly_error_message(error)

        raise GeminiClientError(
            f"Gemini initialization failed: {message}"
        ) from None


def generate_response(chain: Any, inputs: dict) -> Any:
    """
    Execute a LangChain pipeline.

    Raises:
        GeminiClientError: If model execution fails.
    """

    try:
        return chain.invoke(inputs)

    except Exception as error:
        logger.error(
            "Gemini request failed. "
            "Exception type: %s, Status code: %s",
            type(error).__name__,
            get_status_code(error),
        )

        message = get_friendly_error_message(error)

        raise GeminiClientError(
            f"Gemini request failed: {message}"
        ) from None


def extract_text(response: Any) -> str:
    """
    Extract readable text from a LangChain AIMessage.

    Supports string and list-based response content.
    """

    if response is None:
        raise ValueError("Gemini returned an empty response.")

    content = getattr(response, "content", None)

    if isinstance(content, str):
        result = content.strip()

    elif isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, str):
                text_parts.append(block)

            elif isinstance(block, dict) and block.get("type") == "text":
                text = block.get("text", "")

                if isinstance(text, str):
                    text_parts.append(text)

        result = "\n".join(text_parts).strip()

    else:
        raise ValueError(
            "Gemini returned an unsupported response format."
        )

    if not result:
        raise ValueError("Gemini returned no readable text.")

    return result