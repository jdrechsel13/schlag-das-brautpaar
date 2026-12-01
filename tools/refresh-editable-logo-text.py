#!/usr/bin/env python3
"""Create ordinary editable text boxes on the four logo slides."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt


ROOT = Path(__file__).resolve().parents[1]
PRESENTATION = ROOT / "presentation" / "Schlag-das-Vorlage.pptx"
SLIDE_NUMBERS = (23, 25, 39, 50)
TEXT_BOXES = (
    ("Logo Text SCHLAG", "SCHLAG", 4200000, 2280000, 3792000, 850000, 60),
    ("Logo Text DAS", "DAS", 4900000, 3140000, 2392000, 560000, 36),
    ("Logo Text BRAUTPAAR", "BRAUTPAAR", 3500000, 3710000, 5192000, 900000, 60),
)


def remove_existing_logo_text(slide) -> None:
    for shape in list(slide.shapes):
        if shape.name.startswith("Logo Text "):
            shape.element.getparent().remove(shape.element)


def add_text_box(slide, definition) -> None:
    name, text, x, y, width, height, font_size = definition
    shape = slide.shapes.add_textbox(
        Emu(x), Emu(y), Emu(width), Emu(height)
    )
    shape.name = name
    shape.fill.background()
    shape.line.fill.background()

    frame = shape.text_frame
    frame.clear()
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    frame.word_wrap = False
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.CENTER
    run = paragraph.add_run()
    run.text = text
    run.font.name = "Impact"
    run.font.size = Pt(font_size)
    run.font.bold = False
    run.font.color.rgb = RGBColor(0, 0, 0)


def main() -> None:
    deck = Presentation(PRESENTATION)
    for slide_number in SLIDE_NUMBERS:
        slide = deck.slides[slide_number - 1]
        remove_existing_logo_text(slide)
        for definition in TEXT_BOXES:
            add_text_box(slide, definition)

    temporary = PRESENTATION.with_suffix(".pptx.tmp")
    deck.save(temporary)
    temporary.replace(PRESENTATION)
    print(f"Updated {PRESENTATION.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
