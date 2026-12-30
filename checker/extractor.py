"""Extract the text of a DOCX file as blocks: whole paragraphs and table rows."""

from dataclasses import dataclass

from docx import Document
from docx.table import Table


@dataclass
class Block:
    id: str
    text: str
    location: str
    context: str = ""  # The first row of the table, for table rows.


def extract_blocks(file):
    """Extract all blocks, in document order, from a path or a file object."""
    blocks = []
    section = "Start of document"
    paragraph_number = table_number = 0

    def add(text, location, context=""):
        blocks.append(Block(f"B{len(blocks) + 1}", text, location, context))

    for item in Document(file).iter_inner_content():
        if isinstance(item, Table):
            table_number += 1
            rows = [" | ".join(cell.text for cell in row.cells) for row in item.rows]
            for number, row in enumerate(rows, start=1):
                context = f"First table row: {rows[0]}" if number > 1 else ""
                add(row, f"{section}, table {table_number}, row {number}", context)
            continue

        text = item.text.strip()
        if not text:
            continue
        if item.style.name.startswith("Heading"):
            section = text
            paragraph_number = 0
            add(text, f"Heading: {text}")
        elif item.style.name == "Title":
            add(text, f"Heading: {text}")
        else:
            paragraph_number += 1
            add(text, f"{section}, paragraph {paragraph_number}")
    return blocks
