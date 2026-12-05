"""Build lightweight creative review from an exact candidate PDF and recovered references."""

import argparse
import csv
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from .assembly import load_candidate_pdf
from .geometry import Geometry, PT
from .preflight import open_pdf
from .quality import jpeg, load_quality, review_mode
from .review_artifacts import join, png, previews
from .workspace import EngineError, Sources, digest, field, json_bytes, require, write_output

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
    mode = "Technical review" if technical else "Clean review"
    canvas.setTitle(f"{mode} | {manifest['unit']}")
    for title, pages, original_name, original, original_aligned, regenerated in sheets:
        canvas.setFillColor(HexColor(INK))
        canvas.setFont("Helvetica-Bold", 24)
        canvas.drawString(34, 797, f"{title}  /  {mode}")
        canvas.setFont("Helvetica", 11)
        legend = f"{quality['mode'].upper()} • {quality['raster_ppi']} PPI review target"
        if technical:
            legend += "   |   Blue: trim   •   Red: safe area   •   Shading and dashed line: gutter and binding edge"
        canvas.drawString(34, 773, legend)
        columns = [(regenerated, 34, "Candidate", manifest["candidate_id"], True)]
        if original is not None:
            label = "Recovered original" if original_aligned else "Recovered original (unregistered)"
            columns = [(original, 34, label, original_name, original_aligned),
                       (regenerated, 609, "Regenerated candidate", manifest["candidate_id"], True)]
        width = geometry.width * len(pages)
        scale = min(548 / width, 642 / geometry.height)
        for data, x, label, identity, registered in columns:
            canvas.setFillColor(HexColor(INK))
            canvas.setFont("Helvetica-Bold", 14)
            canvas.drawString(x, 742, label)
            canvas.setFont("Helvetica", 8)
            canvas.drawString(x, 726, identity)
            reader = ImageReader(BytesIO(data))
            horizontal, vertical = width * scale, geometry.height * scale
            if not registered:
                pixels_w, pixels_h = reader.getSize()
                image_scale = min(horizontal / pixels_w, vertical / pixels_h)
                horizontal, vertical = pixels_w * image_scale, pixels_h * image_scale
            left = x + (548 - horizontal) / 2
            top = 705 - (geometry.height * scale - vertical) / 2
            canvas.drawImage(reader, left, top - vertical, width=horizontal, height=vertical)
            if technical and registered:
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



def raster_matches(data, pages, geometry):
    with Image.open(BytesIO(data)) as image:
        expected = image.height * geometry.width * len(pages) / geometry.height
        return abs(image.width - expected) <= 2 * len(pages)


def original_raster(sources, entry, inventory, page_count, *, dpi=180):
    name = field(entry, "path", "historical reference", str)
    raw = sources.read(name)
    require(digest(raw) == inventory.get(name), "comparison.original",
            name, digest(raw), "an exact original from the supplied asset inventory")
    if Path(name).suffix.lower() != ".pdf":
        return raw, Path(name).name
    indices = field(entry, "pdf_pages", name, list)
    require(len(indices) == page_count and all(type(index) is int and index >= 0 for index in indices)
            and indices == sorted(set(indices)),
            "comparison.pdf_pages", name, indices, "zero-based PDF page indices")
    images = []
    with open_pdf(raw, name) as document:
        for index in indices:
            require(index < len(document), "comparison.pdf_pages", name, index, "an existing PDF page")
            # Use the same raster scale for each original page.
            pix = document[index].get_pixmap(dpi=dpi, alpha=False, annots=False)
            images.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    require(len({image.height for image in images}) == 1, "comparison.pdf_size",
            name, [image.size for image in images], "original pages of matching heights")
    return png(join(images)), f"{Path(name).name} (PDF pages {', '.join(str(i + 1) for i in indices)})"


def configurations(sources, filename, unit, sheet_names):
    if filename is None:
        return {}, {}
    config = sources.json(filename)
    require(config.get("unit") == unit, "comparison.original_unit", filename, config.get("unit"), unit)
    entries = field(config, "originals", filename, dict)
    require(set(entries) == set(sheet_names), "comparison.originals", filename,
            sorted(entries), sheet_names)
    inventory_name = field(config, "inventory", filename, str)
    rows = csv.DictReader(sources.read(inventory_name).decode("utf-8-sig").splitlines())
    return entries, {row["repository_destination"]: row["sha256"] for row in rows}


def build(candidate, assessment_path, output, mode=None, originals=None):
    sources = Sources()
    # Creative review can show a historical candidate snapshot. Independent review and assembly
    # retain their separate, current-source verification and exact handoff gates.
    manifest, raw = load_candidate_pdf(sources, candidate)
    require(manifest["validation_status"] in {"PASS", "WARNING"}, "comparison.preflight",
            candidate, manifest["validation_status"], "PASS or WARNING")
    quality = load_quality(sources, mode)
    require(review_mode(quality), "comparison.quality", candidate, quality, "draft or detailed-review")
    assessment = sources.json(assessment_path)
    require(assessment.get("candidate_id") == manifest["candidate_id"], "comparison.assessment_candidate",
            assessment_path, assessment.get("candidate_id"), manifest["candidate_id"])
    for key in ASSESSMENT:
        require(isinstance(assessment.get(key), str) and assessment[key].strip(),
                "comparison.assessment", assessment_path, key, "a concise, candidate-specific finding")

    geometry = Geometry(**manifest["profile"]["geometry"])
    pages = manifest["pages"]
    require(len(pages) in (1, 2), "comparison.pages", candidate, pages, "one page or one two-page unit")
    sheets_to_render = {f"page-{page:03}.png": (page,) for page in pages}
    if len(pages) == 2:
        sheets_to_render["spread.png"] = tuple(pages)
    entries, inventory = configurations(sources, originals, manifest["unit"], sheets_to_render)
    replay = previews(raw, pages, geometry, dpi=manifest["preview_settings"]["dpi"])
    sheets = []
    unregistered = []
    for preview, physical in sheets_to_render.items():
        rendered = replay[preview]
        require(digest(rendered) == manifest["artifacts"].get(preview), "comparison.preview",
                preview, digest(rendered), "the manifest-bound PDF-derived preview")
        require(raster_matches(rendered, physical, geometry), "comparison.raster_proportion",
                preview, physical, "physical page proportions to raster rounding precision")
        name, original, aligned = "", None, False
        if entries:
            original, name = original_raster(sources, entries[preview], inventory, len(physical))
            aligned = raster_matches(original, physical, geometry)
            if not aligned:
                unregistered.append(preview)
            original = lightweight(original, physical, geometry, quality)
        title = ("Pages " if len(physical) == 2 else "Page ") + "–".join(map(str, physical))
        sheets.append((title, physical, name, original, aligned,
                       lightweight(rendered, physical, geometry, quality)))

    names = ("original-vs-regenerated-clean.pdf", "original-vs-regenerated-technical.pdf") if originals else (
        "clean-review.pdf", "technical-review.pdf")
    files = {name: render_document(guides, sheets, geometry, manifest, assessment, quality)
             for guides, name in zip((False, True), names)}
    files["sizes.json"] = json_bytes(dict(
        candidate_id=manifest["candidate_id"], pdf_sha256=manifest["pdf_sha256"],
        production_quality=quality, comparison_bytes={name: len(data) for name, data in files.items()},
        historical_inputs={
            entry["path"]: inventory[entry["path"]] for entry in entries.values()
        }, unregistered_historical_sheets=unregistered))
    write_output(output, files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", help="Repository-relative candidate directory")
    parser.add_argument("assessment", help="Repository-relative candidate-specific assessment JSON")
    parser.add_argument("--output", required=True, help="New repository-relative review directory")
    parser.add_argument("--quality", choices=("draft", "detailed-review"))
    parser.add_argument("--originals", help="Historical reference mapping JSON")
    args = parser.parse_args()
    try:
        build(args.candidate, args.assessment, args.output, args.quality, args.originals)
    except EngineError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
