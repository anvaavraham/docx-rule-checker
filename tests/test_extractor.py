"""Run: venv\\Scripts\\python.exe -m unittest discover -s tests -t . -v"""

import io
import unittest
from pathlib import Path

from docx import Document

from checker.extractor import extract_blocks

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def extract_paragraphs(*paragraphs):
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    buffer = io.BytesIO()
    document.save(buffer)
    buffer.seek(0)
    return [block.text for block in extract_blocks(buffer)]


class SampleDocuments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = {
            source.stem: extract_blocks(SAMPLES / f"{source.stem}.docx")
            for source in (SAMPLES / "source").glob("*.md")
        }

    def test_samples_exist(self):
        self.assertEqual(len(self.blocks), 3)

    def test_no_source_line_is_lost_or_split(self):
        for name, blocks in self.blocks.items():
            texts = {block.text for block in blocks}
            source = (SAMPLES / "source" / f"{name}.md").read_text("utf-8")
            for line in source.splitlines():
                if not line or line.startswith("[["):
                    continue
                expected = line.lstrip("%#-+| ")
                with self.subTest(file=name, line=line):
                    self.assertIn(expected, texts)

    def test_table_row_keeps_first_row_as_context(self):
        row = next(
            b
            for b in self.blocks["radar_station"]
            if b.text == "Long range | Range accuracy | 25 m"
        )
        self.assertIn("Mode | Parameter | Value", row.context)
        self.assertIn("3. Performance", row.location)


class Paragraphs(unittest.TestCase):
    def test_keeps_complete_paragraphs_apart(self):
        paragraphs = ["The range is approx. 4.5 km.", "It is stable.", "e.g. sand."]
        self.assertEqual(extract_paragraphs(*paragraphs), paragraphs)

    def test_keeps_typed_list_items_apart(self):
        paragraphs = ["Steps", "1. Open the valve", "2. Start the pump"]
        self.assertEqual(extract_paragraphs(*paragraphs), paragraphs)


if __name__ == "__main__":
    unittest.main()
