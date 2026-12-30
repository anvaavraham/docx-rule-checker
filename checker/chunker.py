"""Group blocks into chunks that are small enough for one model call.

A block is never split. Neighbouring blocks are attached to each chunk as
read-only context, so every block is checked exactly once but is never read alone.
"""

from dataclasses import dataclass, field

from checker.extractor import Block

MAX_WORDS = 1200
CONTEXT_BLOCKS = 2


@dataclass
class Chunk:
    """Blocks to check in one model call, with their neighbours as context."""

    blocks: list[Block]
    before: list[Block] = field(default_factory=list)
    after: list[Block] = field(default_factory=list)


def count_words(block):
    """Count the words of a block, including its context.

    Args:
        block: The Block to count.

    Returns:
        The number of words.
    """
    return len(f"{block.text} {block.context}".split())


def is_heading(block):
    """Tell whether a block is a heading.

    Args:
        block: The Block to look at.

    Returns:
        True if the block is a heading.
    """
    return block.location.startswith("Heading:")


def make_chunks(blocks, max_words=MAX_WORDS, context_blocks=CONTEXT_BLOCKS):
    """Split the blocks of a long document into chunks.

    A chunk exceeds max_words only when it holds a single long block, with the
    headings directly above it.

    Args:
        blocks: All the blocks of the document, in order.
        max_words: The largest number of words in a chunk.
        context_blocks: How many blocks to attach as context on each side.

    Returns:
        A list of Chunk objects. Every block is in exactly one of them.
    """
    groups = []
    current = []
    for block in blocks:
        size = sum(map(count_words, current)) + count_words(block)
        if size > max_words and not all(map(is_heading, current)):
            # Headings at the end belong with the text that follows them.
            cut = len(current)
            while is_heading(current[cut - 1]):
                cut -= 1
            groups.append(current[:cut])
            current = current[cut:]
        current.append(block)
    if current:
        groups.append(current)

    chunks = []
    start = 0
    for group in groups:
        end = start + len(group)
        chunks.append(
            Chunk(
                blocks=group,
                before=blocks[max(0, start - context_blocks) : start],
                after=blocks[end : end + context_blocks],
            )
        )
        start = end
    return chunks
