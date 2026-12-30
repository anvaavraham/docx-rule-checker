"""The user's rules. Each rule keeps its own id and its original wording."""

from dataclasses import dataclass


@dataclass
class Rule:
    id: str
    text: str


def make_rules(texts):
    """Number the rules and ignore empty lines."""
    texts = [text.strip() for text in texts if text.strip()]
    return [Rule(f"R{number}", text) for number, text in enumerate(texts, start=1)]
