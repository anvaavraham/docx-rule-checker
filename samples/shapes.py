"""Word shapes that python-docx cannot create: text boxes and a small flowchart."""

from xml.sax.saxutils import escape

from docx.oxml import parse_xml
from docx.shared import Inches

NAMESPACES = " ".join(
    f'xmlns:{prefix}="http://schemas.{uri}"'
    for prefix, uri in {
        "w": "openxmlformats.org/wordprocessingml/2006/main",
        "wp": "openxmlformats.org/drawingml/2006/wordprocessingDrawing",
        "a": "openxmlformats.org/drawingml/2006/main",
        "mc": "openxmlformats.org/markup-compatibility/2006",
        "wps": "microsoft.com/office/word/2010/wordprocessingShape",
        "wpg": "microsoft.com/office/word/2010/wordprocessingGroup",
    }.items()
)
BLUE, YELLOW = "DCEBF7", "FFF4CE"


def position(x, y, width, height):
    """Describe the place and size of a shape. All values are in inches.

    Args:
        x: Distance from the left edge of the drawing.
        y: Distance from the top edge of the drawing.
        width: Width of the shape.
        height: Height of the shape.

    Returns:
        The XML text.
    """
    x, y, width, height = (Inches(value) for value in (x, y, width, height))
    return f'<a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{width}" cy="{height}"/></a:xfrm>'


def shape(text, x, y, width, height, kind="rect", fill=BLUE, size=9, align="center"):
    """Create a shape with text. Without a fill it is a plain label.

    Args:
        text: The text inside the shape.
        x, y, width, height: Place and size in inches.
        kind: The Word name of the shape, such as rect or diamond.
        fill: The background colour, or None for a label.
        size: The font size in points.
        align: The alignment of the text.

    Returns:
        The XML text.
    """
    look = "<a:noFill/><a:ln><a:noFill/></a:ln>"
    if fill:
        look = (
            f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill><a:ln w="9525">'
            '<a:solidFill><a:srgbClr val="44546A"/></a:solidFill></a:ln>'
        )
    margin = Inches(0.05 if fill else 0)
    return (
        '<wps:wsp><wps:cNvPr id="0" name="Shape"/><wps:cNvSpPr txBox="1"/><wps:spPr>'
        f'{position(x, y, width, height)}<a:prstGeom prst="{kind}"><a:avLst/></a:prstGeom>'
        f"{look}</wps:spPr><wps:txbx><w:txbxContent><w:p><w:pPr>"
        '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'
        f'<w:jc w:val="{align}"/></w:pPr><w:r><w:rPr><w:sz w:val="{size * 2}"/></w:rPr>'
        f"<w:t>{escape(text)}</w:t></w:r></w:p></w:txbxContent></wps:txbx>"
        f'<wps:bodyPr lIns="{margin}" tIns="{margin}" rIns="{margin}" bIns="{margin}" '
        'anchor="ctr"/></wps:wsp>'
    )


def arrow(x, y, width, height):
    """Create an arrow.

    Args:
        x, y: The start of the arrow, in inches.
        width, height: How far it goes to the right and down, in inches.

    Returns:
        The XML text.
    """
    return (
        '<wps:wsp><wps:cNvPr id="0" name="Arrow"/><wps:cNvCnPr/><wps:spPr>'
        f'{position(x, y, width, height)}<a:prstGeom prst="straightConnector1"><a:avLst/>'
        '</a:prstGeom><a:ln w="12700"><a:solidFill><a:srgbClr val="44546A"/></a:solidFill>'
        '<a:tailEnd type="triangle"/></a:ln></wps:spPr><wps:bodyPr/></wps:wsp>'
    )


def add_drawing(document, content, prefix, kind, width, height):
    """Add a paragraph that holds a drawing.

    Args:
        document: The python-docx document to add to.
        content: The XML text of the shapes.
        prefix: The XML prefix of the drawing type, wps or wpg.
        kind: The full name of the drawing type.
        width, height: The size of the drawing in inches.
    """
    drawing_id = len(document.element.body) + 1
    paragraph = document.add_paragraph()
    paragraph._p.append(
        parse_xml(
            f'<w:r {NAMESPACES}><mc:AlternateContent><mc:Choice Requires="{prefix}">'
            '<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{Inches(width)}" cy="{Inches(height)}"/>'
            f'<wp:docPr id="{drawing_id}" name="Drawing {drawing_id}"/>'
            "<wp:cNvGraphicFramePr/><a:graphic><a:graphicData "
            f'uri="http://schemas.microsoft.com/office/word/2010/{kind}">'
            f"{content}</a:graphicData></a:graphic></wp:inline></w:drawing>"
            "</mc:Choice></mc:AlternateContent></w:r>"
        )
    )


def add_text_box(document, text):
    """Add a yellow text box.

    Args:
        document: The python-docx document to add to.
        text: The text inside the box.
    """
    content = shape(text, 0, 0, 5.9, 0.55, fill=YELLOW, size=11, align="left")
    add_drawing(document, content, "wps", "wordprocessingShape", 5.9, 0.55)


def add_flowchart(document, first, second, question, yes, no):
    """Add a flowchart: two steps, then a question with a step for each answer.

    Args:
        document: The python-docx document to add to.
        first, second: The texts of the two steps.
        question: The text of the question.
        yes, no: The texts of the steps that follow each answer.
    """
    width, height = 5.95, 2.15
    size = f'cx="{Inches(width)}" cy="{Inches(height)}"'
    parts = [
        shape(first, 0, 0.25, 1.05, 0.7),
        arrow(1.05, 0.6, 0.35, 0),
        shape(second, 1.4, 0.25, 1.05, 0.7),
        arrow(2.45, 0.6, 0.35, 0),
        shape(question, 2.8, 0, 1.65, 1.2, kind="diamond", fill=YELLOW),
        shape("Yes", 4.45, 0.35, 0.4, 0.2, fill=None),
        arrow(4.45, 0.6, 0.4, 0),
        shape(yes, 4.85, 0.25, 1.05, 0.7),
        shape("No", 3.7, 1.25, 0.4, 0.2, fill=None),
        arrow(3.625, 1.2, 0, 0.35),
        shape(no, 3.1, 1.55, 1.05, 0.55),
    ]
    content = (
        '<wpg:wgp><wpg:cNvGrpSpPr/><wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/>'
        f'<a:ext {size}/><a:chOff x="0" y="0"/><a:chExt {size}/>'
        f"</a:xfrm></wpg:grpSpPr>{''.join(parts)}</wpg:wgp>"
    )
    add_drawing(document, content, "wpg", "wordprocessingGroup", width, height)
