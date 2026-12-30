"""Print the text of a Word document, one block per line, with ids and locations.

Run: python extract_docx.py document.docx
"""

import sys
from zipfile import BadZipFile

from extractor import extract_blocks


def main():
    """Read the file named on the command line and print its blocks."""
    if len(sys.argv) != 2:
        sys.exit("Usage: python extract_docx.py document.docx")
    path = sys.argv[1]
    if not path.lower().endswith(".docx"):
        sys.exit("Wrong file type. A Word document (.docx) is required.")
    try:
        with open(path, "rb") as file:
            blocks = extract_blocks(file)
    except FileNotFoundError:
        sys.exit(f"File not found: {path}")
    except (BadZipFile, KeyError, ValueError):
        sys.exit("This file is not a valid Word document.")
    if not blocks:
        sys.exit("No text was found in this document.")

    sys.stdout.reconfigure(encoding="utf-8")
    for block in blocks:
        note = f" <{block.context}>" if block.context else ""
        print(f"[{block.id}] ({block.location}){note} {' '.join(block.text.split())}")
    print(f"END OF DOCUMENT: {len(blocks)} blocks")


if __name__ == "__main__":
    main()
