"""Couleurs, polices et format 16:9 du diaporama de soutenance."""

from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

INK = RGBColor(0x12, 0x10, 0x0E)
PANEL = RGBColor(0x1C, 0x19, 0x15)
TEXT = RGBColor(0xE8, 0xE4, 0xDC)
MUTED = RGBColor(0x9A, 0x94, 0x8A)
ACCENT = RGBColor(0xE8, 0xA5, 0x4B)

FONT = "Liberation Sans"
MONO = "Liberation Mono"

# 13,333 × 7,5 pouces : le 16:9 standard (12 192 000 × 6 858 000 EMU).
SLIDE_WIDTH = Inches(13.333333333333334)
SLIDE_HEIGHT = Inches(7.5)
ACCENT_BAR = Emu(8 * 914400 // 96)

MARGIN_X = Inches(0.5)
TEXT_WIDTH = Inches(12.333333333333334)
SPLIT_TEXT_WIDTH = Inches(7.2)
SPLIT_IMAGE_WIDTH = Inches(5.2)
SPLIT_GAP = Inches(0.22)
CONTENT_BOTTOM = Inches(6.82)
FOOTER_TOP = Inches(6.98)
FOOTER_HEIGHT = Inches(0.36)

TITLE_PT = Pt(44)
HEADING_PT = Pt(32)
BODY_PT = Pt(20)
CODE_PT = Pt(16)
FOOTER_PT = Pt(12)
KICKER_PT = Pt(15)
CAPTION_PT = Pt(14)
NAME_PT = Pt(18)

MAX_BULLETS = 8
FOOTER_LABEL = "Soutenance CDA — Guitar App"
BLANK_LAYOUT = 6
