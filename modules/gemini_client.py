
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


class ConfigurationError(Exception):
    """Raised when the application configuration is invalid."""


class GeminiClientError(Exception):
    """Raised when Gemini initialization or execution fails."""


def get_status_code(error):
    """
    Extract the HTTP status code from an exception.
    """

    status_code = getattr(error, "status_code", None)

    if status_code is None:
        status_code = getattr(error, "code", None)

    if hasattr(status_code, "value"):
        status_code = status_code.value

    if isinstance(status_code, str) and status_code.isdigit():
        status_code = int(status_code)

    if isinstance(status_code, int):
        return status_code

    # Fallback: check the exception message.
    match = re.search(
        r"\b(400|401|403|408|429|500|502|503|504)\b",
        str(error)
    )

    return int(match.group(1)) if match else None


def get_friendly_error_message(error):
    """
    Convert technical errors into user-friendly messages.
    """

    status_code = get_status_code(error)

    error_messages = {
        400: (
            "Invalid API request. "
            "Check the model configuration and request parameters."
        ),
        401: (
            "Authentication failed. "
            "Check whether your Gemini API key is valid."
        ),
        403: (
            "Access denied. "
            "Check your API permissions and project configuration."
        ),
        408: (
            "The request timed out. "
            "Check your internet connection and try again."
        ),
        429: (
            "API rate limit or quota exceeded. "
            "Wait before trying again."
        ),
        500: (
            "Gemini encountered a server error. "
            "Please try again later."
        ),
        502: (
            "Gemini service is temporarily unavailable. "
            "Please try again later."
        ),
        503: (
            "Gemini service is temporarily unavailable. "
            "Please try again later."
        ),
        504: (
            "The request timed out. "
            "Please try again later."
        ),
    }

    return error_messages.get(
        status_code,
        "An unexpected Gemini or network error occurred. "
        "Check your connection and try again."
    )


def initialize_model():
    """
    Initialize and return the Gemini language model.

    Raises:
        ConfigurationError: If the API key is missing.
        GeminiClientError: If model initialization fails.
    """

    project_directory = Path(__file__).resolve().parent.parent
    env_path = project_directory / ".env"

    load_dotenv(dotenv_path=env_path)

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key or not api_key.strip():
        raise ConfigurationError(
            "GOOGLE_API_KEY is missing or empty. "
            "Check your .env file."
        )

    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=api_key.strip(),
            max_retries=5,
        )

        return llm

    except Exception as error:
        message = get_friendly_error_message(error)

        raise GeminiClientError(
            f"Gemini initialization failed: {message}"
        ) from None


def generate_response(chain, inputs):
    """
    Execute a LangChain pipeline and return the model response.

    Raises:
        GeminiClientError: If Gemini execution fails.
    """

    try:
        return chain.invoke(inputs)

    except Exception as error:
        message = get_friendly_error_message(error)

        raise GeminiClientError(
            f"Gemini request failed: {message}"
        ) from None


def extract_text(response):
    """
    Extract readable text from a LangChain AIMessage.

    Supports string and list-based response content.

    Raises:
        ValueError: If the response contains no usable text.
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
