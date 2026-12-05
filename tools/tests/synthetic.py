"""Create deterministic dummy files. Run with python3 -B -m tools.tests.synthetic."""

from importlib.resources import files
import sys

from PIL import Image, ImageDraw

from tools.book_engine.geometry import PT
from tools.book_engine.review_artifacts import png
from tools.book_engine.workspace import ROOT, json_bytes, path, verify_workspace, write_output

# ReportLab ships Bitstream Vera for examples. This is a package resource of
# installed software and serves as a test font, independent of book assets.
FONT_LICENSE = "Bitstream Vera Fonts Copyright and License (ReportLab bundled resource)"


def write_json(directory, name, obj):
    (directory / name).write_bytes(json_bytes(obj))


def relative(directory):
    return directory.relative_to(ROOT).as_posix()


def fixture(directory, *, alternate=False, single=False):
    prefix = relative(directory)
    trim = [5, 8] if alternate else [6, 9]
    pdf_size = trim if alternate else [6.125, 9.25]
    width, height = (value * PT for value in pdf_size)
    pixels = tuple(int(value * 300 + 0.5) for value in pdf_size)
    config = dict(title="Synthetic Geometry Test", marketplace="kdp_com", locale="en-US",
                  reading_direction="ltr", ink_paper="premium_white", trim_in=trim,
                  interior_pages=24, bleed="none" if alternate else "full",
                  single_pdf_page_in=pdf_size, safe_from_trim_in=0.5, raster_ppi_target=300,
                  body_pt_target=14, heading_pt_target=[22, 26])
    pages = [1] if single else [2, 3]
    edition = "test-no-bleed" if alternate else "test-full-bleed"
    backdrop = Image.new("RGB", (pixels[0] * len(pages), pixels[1]), "#eaf4fb")
    paint = ImageDraw.Draw(backdrop)
    paint.line([(0, pixels[1] // 2), (backdrop.width, pixels[1] // 2 + 120)],
               fill="#2a6dab", width=28)
    paint.rectangle((0, pixels[1] - 430, backdrop.width - 1, pixels[1] - 395), fill="#a0c9e6")
    outputs = {"art.png": png(backdrop)}
    badge = Image.new("RGBA", (180, 180))
    ImageDraw.Draw(badge).polygon([(90, 4), (115, 58), (176, 67), (132, 112), (143, 171),
                                  (90, 143), (37, 171), (48, 112), (4, 67), (65, 58)], fill="#f3bf4c")
    outputs["star.png"] = png(badge)
    bundled = files("reportlab").joinpath("fonts", "Vera.ttf")
    outputs["vera.ttf"] = bundled.read_bytes()
    license_file = files("reportlab").joinpath("fonts", "bitstream-vera-license.txt")
    if license_file.is_file():
        outputs["font-license.txt"] = license_file.read_bytes()
    font = dict(path=f"{prefix}/vera.ttf", version="Bitstream Vera 1.10 (ReportLab bundle)",
                license=FONT_LICENSE, embedding_permitted=True)
    style = dict(family="Vera", weight="regular", size_pt=14, line_spacing_pt=21,
                 paragraph_spacing_pt=5, align="left", color="#16384d")
    left = pages[0]
    content = dict(schema_version=1, blocks={
        "title": "Synthetic spread", "editable": "The blue line crosses the fold.",
        "first": "One item", "second": "Two items", "bubble": "A test label.",
    })
    layout = dict(schema_version=1, edition_id=edition, unit="synthetic-unit", pages=pages,
                  metadata=dict(title="Synthetic test"), fonts={"Vera/regular": font},
                  styles=dict(regular=style, heading={**style, "size_pt": 24, "line_spacing_pt": 30},
                              badge={**style, "align": "center"}),
                  background=dict(path=f"{prefix}/art.png", provenance={"origin": "Pillow synthetic drawing"}),
                  elements=[
                      dict(kind="heading", space="page", page=left, box=[65, 70, 300, 113],
                           block="title", style="heading"),
                      dict(kind="body", space="page", page=left, box=[65, 140, 180, 202],
                           block="editable", style="regular"),
                      dict(kind="checklist", space="page", page=left, box=[65, 225, 238, 287],
                           items=["first", "second"], style="regular", checkbox_pt=11, gap_pt=8,
                           stroke_pt=1, color="#16384d"),
                      dict(kind="writing_line", space="page", page=left, box=[65, 318, 230, 326],
                           stroke_pt=1, color="#16384d"),
                      dict(kind="bubble", space="page" if single else "spread",
                           box=[65, 358, 245, 400] if single else [width + 65, 120, width + 245, 160],
                           block="bubble", style="regular"),
                  ],
                  folios={str(page): dict(mode="badge", path=f"{prefix}/star.png",
                                          size_pt=[43.2, 43.2], offset_from_safe_pt=[5, 5],
                                          style="badge", numeral_box_pt=[5, 10, 38.2, 36],
                                          allow_resample=True, flatten_to_background=True,
                                          provenance={"origin": "Pillow synthetic drawing"}) for page in pages})
    if single:
        layout["elements"][-1]["page"] = left
        layout["folios"]["1"] = dict(mode="omit", reason="Synthetic omission fixture")
    assembly = dict(schema_version=1, config=f"{prefix}/book.json",
                    edition_id=edition, candidates=[dict(directory=f"{prefix}/candidate")])
    for name, record in (("book", config), ("content", content), ("layout", layout), ("assembly", assembly)):
        outputs[f"{name}.json"] = json_bytes(record)
    write_output(prefix, outputs)
    return config, layout, content


def main():
    verify_workspace()
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -B -m tools.tests.synthetic NEW_PROJECT_RELATIVE_DIRECTORY")
    directory = path(sys.argv[1], kind="new")
    fixture(directory)
    print(relative(directory))


if __name__ == "__main__":
    main()
