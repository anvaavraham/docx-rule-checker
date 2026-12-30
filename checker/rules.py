"""The user's rules. Each rule keeps its own id and its original wording."""

from dataclasses import dataclass


@dataclass
class Rule:
    """One rule of the user, with an id such as R1."""

    id: str
    text: str


def make_rules(texts):
    """Number the rules and ignore empty lines.

    Args:
        texts: The lines that the user wrote, one rule per line.

    Returns:
        A list of Rule objects, with the ids R1, R2 and so on.
    """
    texts = [text.strip() for text in texts if text.strip()]
    return [Rule(f"R{number}", text) for number, text in enumerate(texts, start=1)]
