"""Wrap editable copy with the explicitly supplied TrueType font."""

from io import BytesIO
import re
import unicodedata

from reportlab.pdfbase.ttfonts import TTFont, TTFError
from reportlab.pdfbase import pdfmetrics

from .geometry import EPS, contains, number
from .workspace import EngineError, digest, field, require


def select_font(fonts, family, weight, sources, where):
    key = f"{family}/{weight}"
    require(key in fonts, "font.available", where, key, "declared family/weight", "BLOCKED")
    font = fonts[key]
    source = field(font, "path", where, str)
    for entry in ("version", "license"):
        require(bool(field(font, entry, where, str).strip()), f"font.{entry}", where,
                font[entry], "explicit font identity and rights evidence", "BLOCKED")
    require(field(font, "embedding_permitted", where, bool), "font.permission", where,
            font["embedding_permitted"], True, "BLOCKED")
    raw = sources.read(source)
    identifier = "Studio_" + digest(raw)
    if identifier not in pdfmetrics.getRegisteredFontNames():
        try:
            face = TTFont(identifier, BytesIO(raw))
            # Restricted, no-subsetting, or bitmap-only embedding is incompatible with this engine.
            bits = embedding_bits(face)
            require(not bits & 0x0302, "font.embedding_bits", source, bits,
                    "an embeddable TrueType face permitting subsetting and vector outlines", "BLOCKED")
            pdfmetrics.registerFont(face)
        except (TTFError, ValueError, IndexError, KeyError) as error:
            if isinstance(error, EngineError):
                raise
            raise EngineError("font.readability", source, str(error), "supported static TrueType font",
                              "BLOCKED") from error
    return pdfmetrics.getFont(identifier)


def embedding_bits(font):
    # ReportLab's parsed face does not expose fsType. Read the OS/2 header
    # through its table access API. OS/2 version and weight precede fsType.
    table = font.face.get_table("OS/2")
    return int.from_bytes(table[8:10], "big")


def color(value, where):
    require(isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value) is not None,
            "layout.color", where, value, "#RRGGBB")
    return tuple(int(value[i:i + 2], 16) / 255 for i in (1, 3, 5))


def wrap(text, measure, width, where):
    words = text.split()
    if not words:
        return [""]
    lines = []
    current = words[0]
    for word in words[1:]:
        joined = current + " " + word
        if measure(joined) <= width + EPS:
            current = joined
        else:
            lines.append(current)
            current = word
    lines.append(current)
    for line in lines:
        require(measure(line) <= width + EPS, "text.overflow.horizontal", where,
                measure(line), width)
    return lines


def place_text(text, box, style, role, profile, fonts, sources, where):
    require(isinstance(text, str) and bool(text.strip()) and all(
        c == "\n" or unicodedata.category(c)[:1] not in {"C", "M"} and
        unicodedata.bidirectional(c) not in {"R", "AL", "AN"} for c in text),
        "text.script", where, text, "nonempty unshaped left-to-right text with optional line breaks", "BLOCKED")
    font = select_font(fonts, field(style, "family", where, str), field(style, "weight", where, str),
                       sources, where)
    unsupported = sorted({f"U+{ord(c):04X}" for c in text
                          if c != "\n" and not font.face.charToGlyph.get(ord(c))})
    require(not unsupported, "font.glyphs", where, unsupported, "all characters mapped by the explicit font")
    size = number(style.get("size_pt"), where, profile.minimum_font)
    if role == "heading":
        require(profile.heading_target[0] <= size <= profile.heading_target[1],
                "text.heading_size", where, size, profile.heading_target)
    if role == "body":
        require(abs(size - profile.body_target) <= EPS, "text.body_size", where, size, profile.body_target)
    spacing = number(style.get("line_spacing_pt"), where, size)
    paragraph_spacing = number(style.get("paragraph_spacing_pt"), where)
    alignment = field(style, "align", where, str)
    require(alignment in {"left", "center", "right"}, "text.align", where, alignment, "left, center or right")
    rgb = color(style.get("color"), where)
    asc, desc = pdfmetrics.getAscentDescent(font.fontName, size)
    # Pad the advance measure for side bearings and conservative PDF glyph bounds.
    x0, y0, x1, y1 = box
    padding = size * 0.12
    width = x1 - x0 - 2 * padding
    baseline = y0 + size
    tracking = style.get("tracking_pt", 0)
    require(type(tracking) in (float, int) and -size * 0.1 <= tracking <= size * 0.1,
            "text.tracking", where, tracking, "within one tenth of the font size")
    measure = lambda value: font.stringWidth(value, size) + max(0, len(value) - 1) * tracking
    positioned = []
    for index, paragraph in enumerate(text.split("\n")):
        if index:
            baseline += paragraph_spacing
        for line in wrap(paragraph, measure, width, where):
            length = measure(line)
            start = {"left": x0 + padding, "center": (x0 + x1 - length) / 2,
                     "right": x1 - padding - length}[alignment]
            bounds = (start - padding, baseline - max(asc, size),
                      start + length + padding, baseline - min(desc, -size * 0.25))
            require(contains(box, bounds), "text.overflow.vertical", where, bounds, box)
            if line:
                positioned.append(dict(text=line, x=start, baseline=baseline, size=size,
                                       font=font.fontName, rgb=rgb, box=box, tracking=tracking))
            baseline += spacing
    return positioned
