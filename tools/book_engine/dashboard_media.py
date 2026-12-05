"""Embed review-sized derivatives while keeping source paths and candidate identity visible."""

import base64
from html import escape
from io import BytesIO
from pathlib import PurePosixPath

import pymupdf
from PIL import Image

from .assembly import load_candidate_pdf
from .geometry import Geometry
from .preflight import open_pdf
from .quality import jpeg
from .review_artifacts import join, previews
from .workspace import EngineError, digest, require


def embedded_image(image, label, size, quality):
    image.thumbnail(size, Image.Resampling.LANCZOS)
    encoded = base64.b64encode(jpeg(image, quality, subsampling=2).getvalue()).decode("ascii")
    return (f'<img src="data:image/jpeg;base64,{encoded}" width="{image.width}" height="{image.height}" '
            f'alt="{escape(label)}" loading="lazy">')


def artwork_preview(sources, book, relative, label, checksums, *, small=False, anchor=""):
    filename = f"{book}/{relative}"
    raw = sources.read(filename)
    if expected := checksums.get(filename):
        require(digest(raw) == expected, "dashboard.asset_digest", relative, digest(raw), expected)
    # Gallery entries can contain hundreds of megabytes of source artwork.
    sources.data.pop(filename, None)
    if filename.lower().endswith(".pdf"):
        with open_pdf(raw, filename) as document:
            count = len(document)
            require(count > 0, "dashboard.preview_pages", relative, count, "at least one PDF page")
            images = []
            for index in range(count if small else min(2, count)):
                raster = document[index].get_pixmap(dpi=36 if small else 80, colorspace=pymupdf.csRGB,
                                                     alpha=False, annots=False)
                images.append(Image.frombytes("RGB", (raster.width, raster.height), raster.samples))
        dimensions = f"{count} PDF pages · rendered preview"
        if small:
            art = "".join(embedded_image(image, f"{label} · page {index}", (305, 390), 62)
                          for index, image in enumerate(images, 1))
        else:
            image = join(images) if len({item.height for item in images}) == 1 else images[0]
            art = embedded_image(image, label, (780, 640), 82)
    else:
        with Image.open(BytesIO(raw)) as opened:
            dimensions = f"{opened.width} × {opened.height} px · native file"
            image = opened.convert("RGB")
        art = embedded_image(image, label, (360, 280) if small else (780, 640), 66 if small else 82)
    identifier = f' id="{anchor}"' if anchor else ""
    return f"""<details class="artwork"{identifier}>
<summary class="preview">{art}<span>{escape(label)}</span><small>{dimensions} · click to enlarge</small></summary>
<p>Original workspace file <code>{escape(filename)}</code></p>
</details>"""


def candidate_review(sources, book, relative, pages):
    """Render the review from the exact PDF. Overlay geometry only with its recorded manifest."""
    filename = f"{book}/{relative}"
    raw = sources.read(filename)
    directory = PurePosixPath(filename).parent.as_posix()
    manifest = None
    if PurePosixPath(relative).name == "candidate.pdf":
        # A tracker may link a standalone draft without an evidence bundle.
        try:
            manifest, raw = load_candidate_pdf(sources, directory)
        except EngineError as exc:
            if exc.finding["rule"] != "input.exists" or exc.finding["location"] != f"{directory}/manifest.json":
                raise
    figures = []
    if manifest:
        require(manifest["pages"] == pages, "dashboard.candidate_pages", filename, manifest["pages"], pages)
        geometry = Geometry(**manifest["profile"]["geometry"])
        rasters = previews(raw, pages, geometry, guides=True, dpi=80)
        for page in pages:
            for suffix, kind in (("", "Clean"), ("-guides", "Technical")):
                with Image.open(BytesIO(rasters[f"page-{page:03}{suffix}.png"])) as raster:
                    figures.append(review_image(raster, f"Page {page} · {kind} visual preview"))
    else:
        with open_pdf(raw, filename) as document:
            require(len(document) == len(pages), "dashboard.candidate_pages", filename, len(document), len(pages))
            for index, page in enumerate(pages):
                pixmap = document[index].get_pixmap(dpi=80, colorspace=pymupdf.csRGB, alpha=False, annots=False)
                image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
                figures.append(review_image(image, f"Page {page} · Clean visual preview"))
        figures.append("<p>Technical guides require the candidate's geometry manifest.</p>")
    return f"""<details class="records" id="review-{pages[0]}"><summary>Candidate PDF review</summary>
<p>Visual derivatives from the exact candidate PDF. Technical views add trim, safe-area and gutter guides where recorded geometry is available.</p>
<div class="pdf-review">{''.join(figures)}</div>
<p>To open the original PDF, ask Work to open this workspace file <code>{escape(filename)}</code>.</p>
<p>PDF SHA-256 <code>{digest(raw)}</code></p></details>"""


def review_image(image, label):
    return f"""<details class="artwork"><summary class="preview">{embedded_image(image, label, (640, 780), 84)}
<span>{escape(label)}</span><small>Click to enlarge</small></summary></details>"""
