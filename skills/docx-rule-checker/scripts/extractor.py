"""Extract the text of a DOCX file as blocks: paragraphs, table rows and text boxes."""

from dataclasses import dataclass

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

# Word saves each text box twice in the file: once for new versions of Word, and once
# inside a "Fallback" element for old versions. This is the full XML name of that
# element (it is a name, not a link), used to skip the second copy.
OLD_WORD_COPY = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"


@dataclass
class Block:
    """One piece of text from the document, with its id and its location."""

    id: str
    text: str
    location: str
    context: str = ""  # The first row of the table, for table rows.


def text_boxes(element):
    """Find the text boxes that are attached to a paragraph or a table.

    Args:
        element: The XML element of the paragraph or table.

    Returns:
        A list with the text of each text box. Its lines are joined into one string.
    """
    texts = []
    for box in element.iter(qn("w:txbxContent")):
        if any(parent.tag == OLD_WORD_COPY for parent in box.iterancestors()):
            continue
        paragraphs = [Paragraph(p, None).text.strip() for p in box.iter(qn("w:p"))]
        texts.append(" ".join(filter(None, paragraphs)))
    return list(filter(None, texts))


def extract_blocks(file):
    """Extract all the text of a document, in document order.

    Args:
        file: The path of a DOCX file, or an open file object.

    Returns:
        A list of Block objects.
    """
    blocks = []
    section = "Start of document"
    paragraph_number = table_number = box_number = 0

    def add(text, location, context=""):
        """Add a block with the next free id to the list of blocks.

        Args:
            text: The text of the block.
            location: Where the text is in the document, as shown to the user.
            context: The first row of the table, for table rows.
        """
        blocks.append(Block(f"B{len(blocks) + 1}", text, location, context))

    for item in Document(file).iter_inner_content():
        if isinstance(item, Table):
            table_number += 1
            rows = [" | ".join(cell.text for cell in row.cells) for row in item.rows]
            for number, row in enumerate(rows, start=1):
                context = f"First table row: {rows[0]}" if number > 1 else ""
                add(row, f"{section}, table {table_number}, row {number}", context)
        elif text := item.text.strip():
            if item.style.name.startswith("Heading"):
                section = text
                paragraph_number = 0
                add(text, f"Heading: {text}")
            elif item.style.name == "Title":
                add(text, f"Heading: {text}")
            else:
                paragraph_number += 1
                add(text, f"{section}, paragraph {paragraph_number}")

        for text in text_boxes(item._element):
            box_number += 1
            add(text, f"{section}, text box {box_number}")
    return blocks
