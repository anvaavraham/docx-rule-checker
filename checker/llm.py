"""Chat models that return structured output."""

import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

MODEL = "openai:gpt-6.2-sol"  # Does not support temperature.
FALLBACK_MODEL = "google_genai:gemini-3.5-flash-lite"


def structured_model(schema):
    """Create the main model, with a second model as a fallback if it has a key.

    Args:
        schema: The pydantic class that describes the answer.

    Returns:
        A model whose answers are objects of that class.
    """
    load_dotenv()
    main = init_chat_model(model=MODEL).with_structured_output(schema)
    if not os.getenv("GOOGLE_API_KEY"):
        return main
    fallback = init_chat_model(model=FALLBACK_MODEL).with_structured_output(schema)
    return main.with_fallbacks([fallback])
