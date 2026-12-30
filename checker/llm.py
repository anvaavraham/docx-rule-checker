"""Chat models that return structured output."""

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

MODEL = "openai:gpt-6.2-sol"  # Does not support temperature.
SIMPLE_MODEL = "openai:gpt-4o-mini"
FALLBACK_MODEL = "google_genai:gemini-3.5-flash-lite"


def structured_model(schema, model=MODEL):
    """Return a model that answers with an instance of the pydantic schema."""
    load_dotenv()
    main = init_chat_model(model=model).with_structured_output(schema)
    fallback = init_chat_model(model=FALLBACK_MODEL).with_structured_output(schema)
    return main.with_fallbacks([fallback])
