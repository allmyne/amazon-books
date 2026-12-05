"""Derive review PNGs and guide overlays from the actual candidate PDF."""

from io import BytesIO

from PIL import Image, ImageDraw

from .preflight import open_pdf
from .workspace import require


def png(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def previews(data, pages, geometry, guides=False, dpi=120):
    require(type(dpi) is int and 36 <= dpi <= 300, "review.dpi", "preview", dpi, "36–300 integer DPI")
    scale = dpi / 72
    results = {}
    ordinary = []
    overlays = []
    with open_pdf(data, "candidate.pdf") as doc:
        for index, physical in enumerate(pages):
            raster = doc[index].get_pixmap(dpi=dpi, alpha=False, annots=False)
            image = Image.frombytes("RGB", (raster.width, raster.height), raster.samples)
            ordinary.append(image)
            results[f"page-{physical:03}.png"] = png(image)
            if guides:
                overlay = Image.new("RGBA", image.size)
                drawing = ImageDraw.Draw(overlay)
                gutter = ((geometry.safe(physical)[2], 0, geometry.width, geometry.height)
                          if physical % 2 == 0 else (0, 0, geometry.safe(physical)[0], geometry.height))
                drawing.rectangle(pixel_rect(gutter, scale), fill=(200, 0, 60, 55))
                drawing.rectangle(pixel_rect(geometry.trim(physical), scale), outline="#008be0", width=2)
                drawing.rectangle(pixel_rect(geometry.safe(physical), scale), outline="#00b637", width=2)
                proof = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
                overlays.append(proof)
                results[f"page-{physical:03}-guides.png"] = png(proof)
    if len(ordinary) == 2:
        results["spread.png"] = png(join(ordinary))
        if guides:
            results["spread-guides.png"] = png(join(overlays))
    return results


def pixel_rect(box, scale):
    return tuple(round(value * scale) for value in box)


def join(images):
    canvas = Image.new("RGB", (sum(image.width for image in images), images[0].height))
    offset = 0
    for image in images:
        canvas.paste(image, (offset, 0))
        offset += image.width
    return canvas
