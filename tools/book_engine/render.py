"""Render live type and vector controls above an opaque artwork layer."""

from dataclasses import asdict
from importlib.metadata import version
from io import BytesIO

from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from . import VERSION
from .configuration import load_profile
from .images import composite
from .layout import plan
from .preflight import inspect_pdf
from .quality import jpeg, load_quality, review_mode
from .review_artifacts import previews
from .workspace import Sources, digest, json_bytes, path, require, write_output


def dependency_versions():
    return {name: version(name) for name in ("Pillow", "PyMuPDF", "reportlab")}


def render_pdf(unit, geometry, quality=None):
    buffer = BytesIO()
    first_font = next((line["font"] for record in unit["plan"].values() for line in record["lines"]), None)
    canvas = Canvas(buffer, pagesize=(geometry.width, geometry.height), invariant=True,
                    pageCompression=1, initialFontName=first_font)
    canvas.setCreator(f"Book engine {VERSION}")
    canvas.setTitle("")
    canvas.setAuthor("")
    for key, value in unit["metadata"].items():
        getattr(canvas, f"set{key.capitalize()}")(value)
    if quality is not None:
        subject = unit["metadata"].get("subject", "")
        canvas.setSubject(f"{quality['mode'].upper()} | {subject}".rstrip(" |"))
    for physical in unit["pages"]:
        canvas.setTrimBox(geometry.trim(physical))
        canvas.setBleedBox(geometry.media)
        page = unit["plan"][physical]
        art = page["background"]
        for item in page["images"]:
            record = composite(art, item["image"], item["box"], geometry, item["where"])
            require(not record["resampled"] or item["resample"], "image.resampling", item["where"],
                    [item["image"].size, record["output_pixels"]], "explicit allow_resample")
            item["compositing"] = record
        page["composed_raster_sha256"] = digest(art.tobytes())
        image = art
        if review_mode(quality):
            image = jpeg(art, quality["jpeg_quality"])
            page["embedded_jpeg_sha256"] = digest(image.getvalue())
        canvas.drawImage(ImageReader(image), 0, 0, geometry.width, geometry.height)
        for vector in page["vectors"]:
            canvas.setStrokeColorRGB(*vector["rgb"])
            canvas.setLineWidth(vector["width"])
            x0, y0, x1, y1 = vector["rect"]
            if vector["kind"] == "checkbox":
                canvas.rect(x0, geometry.height - y1, x1 - x0, y1 - y0)
            else:
                canvas.line(x0, geometry.height - y0, x1, geometry.height - y1)
        for line in page["lines"]:
            canvas.setFillColorRGB(*line["rgb"])
            if line.get("tracking"):
                text = canvas.beginText(line["x"], geometry.height - line["baseline"])
                text.setFont(line["font"], line["size"])
                text.setCharSpace(line["tracking"])
                text.textLine(line["text"])
                text.setCharSpace(0)
                canvas.drawText(text)
            else:
                canvas.setFont(line["font"], line["size"])
                canvas.drawString(line["x"], geometry.height - line["baseline"], line["text"])
        canvas.showPage()
    canvas.save()
    return buffer.getvalue()


def render_candidate(config, layout, content, output, *, book_layout=None, typography=None,
                     guides=False, dpi=None, quality=None):
    path(output, kind="new")
    sources = Sources()
    profile = load_profile(sources, config, book_layout, typography)
    mode = load_quality(sources, quality)
    if dpi is None:
        dpi = mode["raster_ppi"] or 120
    unit = plan(sources, profile, layout, content, quality=mode)
    raw = render_pdf(unit, profile.geometry, mode)
    validation = inspect_pdf(raw, "candidate.pdf", profile, unit["pages"], unit["plan"], quality=mode)
    report = validation.result()
    files = {"candidate.pdf": raw, "preflight.json": json_bytes(report),
             "preflight.txt": validation.text().encode()}
    if report["status"] in {"PASS", "WARNING"}:
        files.update(previews(raw, unit["pages"], profile.geometry, guides, dpi))
    evidence = {str(page): {
        "lines": record["lines"], "boxes": record["boxes"], "checks": record["checks"],
        "vectors": record["vectors"], "composed_raster_sha256": record["composed_raster_sha256"],
        "components": [{k: item[k] for k in ("where", "inspection", "compositing")} for item in record["images"]],
    } for page, record in unit["plan"].items()}
    if review_mode(mode):
        for page, record in unit["plan"].items():
            evidence[str(page)]["embedded_jpeg_sha256"] = record["embedded_jpeg_sha256"]
    manifest = dict(schema_version=1, engine_version=VERSION, dependencies=dependency_versions(),
                    unit=unit["unit"], edition_id=unit["edition"], pages=unit["pages"],
                    sources=sources.hashes(), illustration=dict(path=unit["art"], **unit["art_process"]),
                    content_sha256=digest(sources.read(content)), layout_sha256=digest(sources.read(layout)),
                    profile=asdict(profile), pdf_metadata=unit["metadata"], evidence=evidence,
                    validation_status=report["status"], pdf_sha256=digest(raw),
                    artifacts={name: digest(raw) for name, raw in files.items()},
                    production_quality=mode, preview_settings=dict(dpi=dpi, guides=guides))
    manifest["candidate_id"] = digest(json_bytes(manifest))
    files["manifest.json"] = json_bytes(manifest)
    write_output(output, files)
    return manifest
