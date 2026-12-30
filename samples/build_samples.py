"""Build the demo DOCX files from samples/source/*.md.

Run: venv\\Scripts\\python.exe samples\\build_samples.py
"""

from pathlib import Path

from docx import Document
from docx.shared import Pt
from shapes import add_flowchart, add_text_box

HERE = Path(__file__).resolve().parent


def add_table(document, rows):
    table = document.add_table(len(rows), len(rows[0]), style="Table Grid")
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            run = table.cell(r, c).paragraphs[0].add_run(value)
            run.bold = r == 0
    document.add_paragraph()


def build(source, target):
    document = Document()
    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11.5)
    normal.paragraph_format.space_after = Pt(9)
    normal.paragraph_format.line_spacing = 1.3

    title = ""
    table_rows = []
    for line in [*source.read_text(encoding="utf-8").splitlines(), ""]:
        if line.startswith("| "):
            table_rows.append([cell.strip() for cell in line[2:].split(" | ")])
            continue
        if table_rows:
            add_table(document, table_rows)
            table_rows = []
        if not line:
            continue
        if line.startswith("% ") and not title:
            title = line[2:]
            document.add_heading(title, level=0)
        elif line.startswith("% "):
            document.add_paragraph(line[2:])
        elif line == "[[pagebreak]]":
            document.add_page_break()
        elif line.startswith("[[textbox]] "):
            add_text_box(document, line.removeprefix("[[textbox]] "))
        elif line.startswith("[[flowchart]] "):
            add_flowchart(document, *line.removeprefix("[[flowchart]] ").split(" | "))
        elif line.startswith("## "):
            document.add_heading(line[3:], level=2)
        elif line.startswith("# "):
            document.add_heading(line[2:], level=1)
        elif line.startswith("- "):
            document.add_paragraph(line[2:], style="List Bullet")
        elif line.startswith("+ "):
            document.add_paragraph(line[2:], style="List Number")
        else:
            document.add_paragraph(line)
    document.save(target)


def main():
    for source in sorted((HERE / "source").glob("*.md")):
        target = HERE / f"{source.stem}.docx"
        build(source, target)
        print(f"Created {target}")


if __name__ == "__main__":
    main()
