"""Build the demo DOCX files from samples/source/*.md.

Each source contains deliberate "traps": Word structures that commonly make text
extraction lose, reorder or split content. The complete text of every trap is
written to extraction_traps.json, so extraction methods can be compared.

Run: venv\\Scripts\\python.exe samples\\build_samples.py
"""

import json
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.text import WD_BREAK
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import parse_xml
from docx.shared import Pt

HERE = Path(__file__).resolve().parent
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = f'xmlns:w="{W}" xmlns:r="{R}" xmlns:v="urn:schemas-microsoft-com:vml"'
FOOTNOTES_TYPE = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"
)


def run_xml(text, tag="t"):
    return f'<w:r><w:{tag} xml:space="preserve">{escape(text)}</w:{tag}></w:r>'


class SampleBuilder:
    def __init__(self, source):
        self.name = source.stem + ".docx"
        self.lines = source.read_text(encoding="utf-8").splitlines()
        self.doc = Document()
        self.traps = []
        self.footnotes = []
        self.title = ""

        normal = self.doc.styles["Normal"]
        normal.font.name = "Calibri"
        normal.font.size = Pt(11.5)
        normal.paragraph_format.space_after = Pt(9)
        normal.paragraph_format.line_spacing = 1.3

    def trap(self, kind, *expected):
        """Record text that a good extractor returns, one string per unit."""
        self.traps.append(
            {"file": self.name, "kind": kind, "expected": list(expected)}
        )

    def build(self, out_dir):
        table_rows = []
        for line in [*self.lines, ""]:
            if line.startswith("| "):
                table_rows.append([cell.strip() for cell in line[2:].split(" | ")])
                continue
            if table_rows:
                self.add_table(table_rows)
                table_rows = []
            if line.strip():
                self.add_line(line)
        self.add_header_footer()
        self.attach_footnotes()
        self.doc.save(out_dir / self.name)
        return self.traps

    def add_line(self, line):
        doc = self.doc
        if line.startswith("% "):
            if not self.title:
                self.title = line[2:]
                doc.add_heading(self.title, level=0)
            else:
                doc.add_paragraph(line[2:])
        elif line == "[[pagebreak]]":
            doc.add_page_break()
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=2)
        elif line.startswith("# "):
            doc.add_heading(line[2:], level=1)
        elif line.startswith("- "):
            doc.add_paragraph(line[2:], style="List Bullet")
        elif line.startswith("+ "):
            doc.add_paragraph(line[2:], style="List Number")
        elif line.startswith("{"):
            kind, text = line[1:].split("} ", 1)
            getattr(self, f"trap_{kind}")(text.split("|"))
        else:
            doc.add_paragraph(line)

    def add_table(self, rows):
        table = self.doc.add_table(len(rows), len(rows[0]), style="Table Grid")
        merged = False
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                if value == "^":
                    table.cell(r - 1, c).merge(table.cell(r, c))
                    merged = True
                else:
                    table.cell(r, c).text = value
        for cell in table.rows[0].cells:
            for run in cell.paragraphs[0].runs:
                run.bold = True
        self.doc.add_paragraph()
        if merged:
            # Each row needs its group label, which is stored only in the first row.
            label = ""
            expected = []
            for row in rows[1:]:
                label = label if row[0] == "^" else row[0]
                expected.append(" | ".join([label, *row[1:]]))
            self.trap("merged_cells", *expected)

    # --- Traps -----------------------------------------------------------------

    def trap_runs(self, parts):
        """One sentence stored as several differently formatted runs."""
        paragraph = self.doc.add_paragraph()
        for i, part in enumerate(parts):
            paragraph.add_run(part).bold = i % 2 == 1
        self.trap("split_runs", "".join(parts))

    def trap_break(self, parts):
        """A manual line break (Shift+Enter) inside one paragraph."""
        paragraph = self.doc.add_paragraph(parts[0])
        paragraph.runs[0].add_break()
        paragraph.add_run(parts[1])
        self.trap("soft_line_break", " ".join(parts))

    def trap_hardwrap(self, parts):
        """One sentence that the author split into two paragraphs with Enter."""
        for part in parts:
            self.doc.add_paragraph(part)
        self.trap("sentence_across_paragraphs", " ".join(parts))

    def trap_pagebreak(self, parts):
        """A page break in the middle of a sentence."""
        paragraph = self.doc.add_paragraph(parts[0])
        paragraph.add_run().add_break(WD_BREAK.PAGE)
        paragraph.add_run(parts[1])
        self.trap("page_break_in_sentence", " ".join(parts))

    def trap_tracked(self, parts):
        """A tracked change: deleted text must be dropped, inserted text kept."""
        before, deleted, inserted, after = parts
        attrs = 'w:author="Reviewer" w:date="2026-01-01T00:00:00Z"'
        element = parse_xml(
            f"<w:p {NS}>{run_xml(before)}"
            f'<w:del w:id="901" {attrs}>{run_xml(deleted, "delText")}</w:del>'
            f'<w:ins w:id="902" {attrs}>{run_xml(inserted)}</w:ins>'
            f"{run_xml(after)}</w:p>"
        )
        self.doc.add_paragraph()._p.getparent().replace(
            self.doc.paragraphs[-1]._p, element
        )
        self.trap("tracked_change", before + inserted + after)

    def trap_textbox(self, parts):
        """Text inside a floating shape."""
        box = parse_xml(
            f"<w:r {NS}><w:pict>"
            '<v:rect style="width:430pt;height:55pt" fillcolor="#fff4ce">'
            f"<v:textbox><w:txbxContent><w:p>{run_xml(parts[0])}</w:p>"
            "</w:txbxContent></v:textbox></v:rect></w:pict></w:r>"
        )
        self.doc.add_paragraph()._p.append(box)
        self.trap("text_box", parts[0])

    def trap_link(self, parts):
        """A hyperlink in the middle of a sentence."""
        before, label, after = parts
        paragraph = self.doc.add_paragraph(before)
        rel_id = self.doc.part.relate_to(
            "https://example.com/", RT.HYPERLINK, is_external=True
        )
        paragraph._p.append(
            parse_xml(
                f'<w:hyperlink {NS} r:id="{rel_id}">{run_xml(label)}</w:hyperlink>'
            )
        )
        paragraph.add_run(after)
        self.trap("hyperlink", "".join(parts))

    def trap_nested(self, parts):
        """A table inside a table cell."""
        label, *values = parts
        outer = self.doc.add_table(1, 2, style="Table Grid")
        outer.cell(0, 0).text = label
        inner = outer.cell(0, 1).add_table(len(values) // 2, 2)
        inner.style = "Table Grid"
        for i, value in enumerate(values):
            inner.cell(i // 2, i % 2).text = value
        self.doc.add_paragraph()
        self.trap("nested_table", label, *values)

    def trap_footnote(self, parts):
        """A footnote, which Word stores in a separate XML part."""
        body, note = parts
        self.footnotes.append(note)
        paragraph = self.doc.add_paragraph(body)
        paragraph._p.append(
            parse_xml(
                f'<w:r {NS}><w:rPr><w:vertAlign w:val="superscript"/></w:rPr>'
                f'<w:footnoteReference w:id="{len(self.footnotes)}"/></w:r>'
            )
        )
        self.trap("footnote", body, note)

    def attach_footnotes(self):
        if not self.footnotes:
            return
        notes = "".join(
            f'<w:footnote w:id="{i}"><w:p><w:r><w:rPr>'
            '<w:vertAlign w:val="superscript"/></w:rPr><w:footnoteRef/></w:r>'
            f"{run_xml(' ' + note)}</w:p></w:footnote>"
            for i, note in enumerate(self.footnotes, start=1)
        )
        xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f"<w:footnotes {NS}>"
            '<w:footnote w:type="separator" w:id="-1">'
            "<w:p><w:r><w:separator/></w:r></w:p></w:footnote>"
            '<w:footnote w:type="continuationSeparator" w:id="0">'
            "<w:p><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>"
            f"{notes}</w:footnotes>"
        )
        part = Part(
            PackURI("/word/footnotes.xml"),
            FOOTNOTES_TYPE,
            xml.encode("utf-8"),
            self.doc.part.package,
        )
        self.doc.part.relate_to(part, RT.FOOTNOTES)

    def add_header_footer(self):
        section = self.doc.sections[0]
        section.header.paragraphs[0].text = self.title
        footer = "Demo document. Design life of the system: 15 years."
        section.footer.paragraphs[0].text = footer
        self.trap("header_footer", self.title, footer)


def main():
    traps = []
    for source in sorted((HERE / "source").glob("*.md")):
        builder = SampleBuilder(source)
        traps.extend(builder.build(HERE))
        print(f"Created {HERE / builder.name}")
    out = HERE / "extraction_traps.json"
    out.write_text(json.dumps(traps, indent=2), encoding="utf-8")
    print(f"Created {out} ({len(traps)} traps)")


if __name__ == "__main__":
    main()
