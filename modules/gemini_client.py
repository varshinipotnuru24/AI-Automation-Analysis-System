import os
import re
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


def initialize_model():
    """
    Initialize and return the Gemini language model.

    Raises:
        ValueError: If the API key is missing.
    """

    # Locate the project's .env file.
    project_directory = Path(__file__).resolve().parent.parent
    env_path = project_directory / ".env"

    # Load environment variables.
    load_dotenv(dotenv_path=env_path)

    # Retrieve API key.
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key or not api_key.strip():
        raise ValueError(
            "GOOGLE_API_KEY is missing or empty. "
            "Check your .env file."
        )

    # Initialize Gemini.
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key.strip(),
        max_retries=5,
    )

    return llm


def generate_response(chain, inputs):
    """
    Execute a LangChain and return the model response.

    Raises:
        Exception: Re-raises API or execution errors
        after displaying a user-friendly message.
    """

    try:
        response = chain.invoke(inputs)
        return response

    except Exception as error:

        error_message = str(error)

        # Retrieve HTTP status information when available.
        error_code = getattr(error, "status_code", None)

        if error_code is None:
            error_code = getattr(error, "code", None)

        if hasattr(error_code, "value"):
            error_code = error_code.value

        # Fallback for errors that store the status in their message.
        if error_code is None:
            match = re.search(
                r"\b(400|401|403|408|429|500|502|503|504)\b",
                error_message
            )

            if match:
                error_code = int(match.group(1))

        print("\n" + "=" * 50)
        print("GEMINI API ERROR")
        print("=" * 50)

        if error_code == 429:
            print("Problem: API rate limit or quota exceeded.")
            print("Solution: Wait before trying again.")

        elif error_code == 503:
            print("Problem: Gemini service is temporarily unavailable.")
            print("Solution: Try again after some time.")

        elif error_code in (401, 403):
            print("Problem: Authentication or permission failure.")
            print("Solution: Check your API key and API access.")

        elif error_code == 400:
            print("Problem: Invalid API request.")
            print("Solution: Check the model and request parameters.")

        elif error_code in (408, 504):
            print("Problem: Request timed out.")
            print("Solution: Check your connection and retry.")

        elif error_code in (500, 502):
            print("Problem: Gemini server encountered an error.")
            print("Solution: Try again later.")

        else:
            print("Problem: Unexpected API or network error.")
            print("Error type:", type(error).__name__)

        print("=" * 50)

        # Preserve the original exception.
        raise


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

            elif isinstance(block, dict):

                if block.get("type") == "text":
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