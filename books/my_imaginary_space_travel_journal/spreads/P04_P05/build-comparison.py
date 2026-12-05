"""Build the clean and technical owner-review PDFs for an exact pages 4–5 candidate."""

import argparse
import csv
from io import BytesIO
from pathlib import Path
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape

from PIL import Image

ROOT = Path(__file__).absolute().parents[4]
if Path.cwd() != ROOT or ROOT.resolve() != ROOT:
    raise SystemExit("Run from the verified physical project root.")
sys.path.insert(0, str(ROOT))

from tools.book_engine.assembly import load_candidate
from tools.book_engine.geometry import Geometry, PT
from tools.book_engine.quality import jpeg, load_quality, review_mode
from tools.book_engine.review_artifacts import previews
from tools.book_engine.workspace import EngineError, Sources, digest, json_bytes, require, write_output

BOOK = "books/my_imaginary_space_travel_journal"
UNIT = f"{BOOK}/spreads/P04_P05"
SHEETS = (
    ("Page 4", (4,), f"{UNIT}/references/artwork/Page_04_SafeLayout_Review_300dpi.png", "page-004.png"),
    ("Page 5", (5,), f"{UNIT}/references/artwork/Page_05_SafeLayout_Review_300dpi.png", "page-005.png"),
    ("Pages 4–5", (4, 5), f"{BOOK}/book_bible/references/panoramic-design/"
     "Pages_04-05_Panoramic_Master_SafeLayout_Review.png", "spread.png"),
)
ASSESSMENT = (
    "visual_quality", "character_consistency", "typography", "composition",
    "margin_improvements", "intentional_content_changes", "remaining_problems",
)
PAPER_W, PAPER_H = 1191, 842  # Landscape A3 review sheet, independent of book trim.
BLUE, RED, INK = "#0074C8", "#D01C40", "#15294B"


def draw_guides(canvas, pages, geometry, left, top, scale):
    for index, page in enumerate(pages):
        x = left + index * geometry.width * scale
        safe = geometry.safe(page)
        inside = safe[2] if page % 2 == 0 else safe[0]
        seam = geometry.width if page % 2 == 0 else 0
        canvas.saveState()
        canvas.setFillColor(HexColor(RED), alpha=0.16)
        canvas.rect(x + min(inside, seam) * scale, top - geometry.height * scale,
                    abs(seam - inside) * scale, geometry.height * scale, stroke=0, fill=1)
        canvas.setStrokeColor(HexColor(INK))
        canvas.setDash(4, 3)
        canvas.line(x + seam * scale, top, x + seam * scale, top - geometry.height * scale)
        canvas.restoreState()
        for (x0, y0, x1, y1), color in ((geometry.trim(page), BLUE), (safe, RED)):
            canvas.setStrokeColor(HexColor(color))
            canvas.rect(x + x0 * scale, top - y1 * scale,
                        (x1 - x0) * scale, (y1 - y0) * scale, stroke=1, fill=0)


def render_document(technical, sheets, geometry, manifest, assessment, quality):
    output = BytesIO()
    canvas = Canvas(output, pagesize=(PAPER_W, PAPER_H), invariant=1, pageCompression=1)
    mode = "Technical comparison" if technical else "Clean comparison"
    canvas.setTitle(f"{mode} | Assignment 08 pages 4–5")
    for title, pages, original_name, original, regenerated in sheets:
        canvas.setFillColor(HexColor(INK))
        canvas.setFont("Helvetica-Bold", 24)
        canvas.drawString(34, 797, f"{title}  /  {mode}")
        canvas.setFont("Helvetica", 11)
        legend = f"{quality['mode'].upper()} • {quality['raster_ppi']} PPI review target"
        if technical:
            legend += "   |   Blue: trim   •   Red: safe area   •   Shading and dashed line: gutter and binding edge"
        canvas.drawString(34, 773, legend)
        columns = ((original, 34, "Recovered original"), (regenerated, 609, "Regenerated candidate"))
        width = geometry.width * len(pages)
        scale = min(548 / width, 642 / geometry.height)
        for data, x, label in columns:
            canvas.setFillColor(HexColor(INK))
            canvas.setFont("Helvetica-Bold", 14)
            canvas.drawString(x, 742, label)
            canvas.setFont("Helvetica", 8)
            identity = Path(original_name).name if x == 34 else manifest["candidate_id"]
            canvas.drawString(x, 726, identity)
            left = x + (548 - width * scale) / 2
            canvas.drawImage(ImageReader(BytesIO(data)), left, 705 - geometry.height * scale,
                             width=width * scale, height=geometry.height * scale)
            if technical:
                draw_guides(canvas, pages, geometry, left, 705, scale)
        canvas.showPage()
    canvas.setFillColor(HexColor(INK))
    canvas.setFont("Helvetica-Bold", 24)
    canvas.drawString(34, 797, "Producer assessment")
    canvas.setFont("Helvetica", 11)
    canvas.drawString(34, 768, f"Candidate ID  {manifest['candidate_id']}")
    canvas.drawString(34, 748, f"Candidate PDF SHA-256  {manifest['pdf_sha256']}")
    style = ParagraphStyle("assessment", fontName="Helvetica", fontSize=13, leading=18,
                           textColor=HexColor(INK))
    top = 708
    for key in ASSESSMENT:
        label = key.replace("_", " ").capitalize()
        paragraph = Paragraph(f"<b>{label}</b> {escape(assessment[key])}", style)
        _, height = paragraph.wrap(PAPER_W - 68, 680)
        require(top - height >= 44, "comparison.assessment_fit", key, top - height,
                "a concise assessment that fits on one sheet")
        paragraph.drawOn(canvas, 34, top - height)
        top -= height + 18
    canvas.showPage()
    canvas.save()
    return output.getvalue()


def lightweight(data, pages, geometry, quality):
    with Image.open(BytesIO(data)) as original:
        ppi = quality["raster_ppi"]
        raster = original.convert("RGB")
        raster.thumbnail((round(geometry.width * len(pages) * ppi / PT),
                          round(geometry.height * ppi / PT)), Image.Resampling.LANCZOS)
        # Review sheets benefit from lighter color sampling; the candidate JPEG keeps 4:4:4.
        subsampling = 2 if quality["mode"] == "draft" else 0
        return jpeg(raster, quality["jpeg_quality"], subsampling=subsampling).getvalue()


def build(candidate, assessment_path, output, mode=None):
    sources = Sources()
    manifest, raw = load_candidate(sources, candidate, verify_sources=True)
    require(manifest["unit"] == "P04_P05" and manifest["pages"] == [4, 5],
            "comparison.unit", candidate, (manifest["unit"], manifest["pages"]), "P04_P05, pages 4 and 5")
    require(manifest["validation_status"] in {"PASS", "WARNING"}, "comparison.preflight",
            candidate, manifest["validation_status"], "PASS or WARNING")
    mode = mode or (manifest.get("production_quality") or {}).get("mode")
    quality = load_quality(sources, mode if mode != "final-print" else "draft")
    require(review_mode(quality), "comparison.quality", candidate, quality, "draft or detailed-review")
    assessment = sources.json(assessment_path)
    require(assessment.get("candidate_id") == manifest["candidate_id"], "comparison.assessment_candidate",
            assessment_path, assessment.get("candidate_id"), manifest["candidate_id"])
    for key in ASSESSMENT:
        require(isinstance(assessment.get(key), str) and assessment[key].strip(),
                "comparison.assessment", assessment_path, key, "a concise, candidate-specific finding")

    geometry = Geometry(**manifest["profile"]["geometry"])
    require((geometry.width, geometry.height) == (441, 666), "comparison.geometry",
            candidate, (geometry.width, geometry.height), "441 by 666 PDF points")
    dpi = manifest["preview_settings"]["dpi"]
    replay = previews(raw, manifest["pages"], geometry, dpi=dpi)
    inventory = {row["repository_destination"]: row["sha256"] for row in
                 csv.DictReader(sources.read(f"{BOOK}/sources/asset_inventory.csv").decode().splitlines())}
    sheets = []
    for title, pages, original_path, preview in SHEETS:
        original = sources.read(original_path)
        require(digest(original) == inventory.get(original_path), "comparison.original",
                original_path, digest(original), inventory.get(original_path))
        rendered = replay[preview]
        require(digest(rendered) == manifest["artifacts"].get(preview), "comparison.preview",
                preview, digest(rendered), "the manifest-bound PDF-derived preview")
        # Assign both complete rasters to the same physical canvas. Allow only pixel rounding.
        for data in (original, rendered):
            with Image.open(BytesIO(data)) as image:
                expected = image.height * geometry.width * len(pages) / geometry.height
                require(abs(image.width - expected) <= 2 * len(pages), "comparison.raster_proportion",
                        title, image.size, "physical page proportions to raster rounding precision")
        sheets.append((title, pages, original_path, lightweight(original, pages, geometry, quality),
                       lightweight(rendered, pages, geometry, quality)))

    files = {
        f"original-vs-regenerated-{label}.pdf": render_document(guides, sheets, geometry, manifest, assessment, quality)
        for label, guides in (("clean", False), ("technical", True))
    }
    sizes = {name: len(data) for name, data in files.items()}
    files["sizes.json"] = json_bytes(dict(production_quality=quality, comparison_bytes=sizes))
    write_output(output, files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", help="Repository-relative candidate directory")
    parser.add_argument("assessment", help="Repository-relative candidate-specific assessment JSON")
    parser.add_argument("--output", required=True, help="New repository-relative review directory")
    parser.add_argument("--quality", choices=("draft", "detailed-review"), help="Comparison PDF quality override")
    args = parser.parse_args()
    try:
        build(args.candidate, args.assessment, args.output, args.quality)
    except EngineError as error:
        parser.exit(1, f"{error}\n")
