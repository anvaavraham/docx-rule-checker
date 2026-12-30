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
    blocks: list[Block]
    before: list[Block] = field(default_factory=list)
    after: list[Block] = field(default_factory=list)

    @property
    def location(self):
        first, last = self.blocks[0].location, self.blocks[-1].location
        return first if first == last else f"{first} - {last}"


def count_words(block):
    return len(f"{block.text} {block.context}".split())


def is_heading(block):
    return block.location.startswith("Heading:")


def make_chunks(blocks, max_words=MAX_WORDS, context_blocks=CONTEXT_BLOCKS):
    """Split blocks into chunks of up to max_words.

    A chunk exceeds max_words only when it holds a single long block, with the
    headings directly above it.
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
