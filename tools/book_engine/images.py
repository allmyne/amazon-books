"""Measure raster art and split facing pages without changing the source."""

from io import BytesIO

from PIL import Image, UnidentifiedImageError

from .geometry import EPS, PT
from .workspace import EngineError, digest, require


# EPS and other delegate-capable formats stay outside the production decoder.
RASTER_FORMATS = ("PNG", "JPEG", "TIFF", "WEBP", "BMP", "GIF")


def open_image(raw, where):
    try:
        with Image.open(BytesIO(raw), formats=RASTER_FORMATS) as opened:
            require(getattr(opened, "n_frames", 1) == 1, "image.frames", where,
                    getattr(opened, "n_frames", 1), 1, "BLOCKED")
            opened.load()
            return opened
    except (OSError, UnidentifiedImageError, Image.DecompressionBombError) as error:
        raise EngineError("image.readability", where, str(error), f"a readable single-image raster in {', '.join(RASTER_FORMATS)}") from error


def metrics(image, placement):
    x0, y0, x1, y1 = placement
    return image.width * PT / (x1 - x0), image.height * PT / (y1 - y0)


def inspect(raw, where, placement=None, provenance=None):
    image = open_image(raw, where)
    profile = image.info.get("icc_profile")
    return dict(format=image.format, pixels=image.size, aspect_ratio=image.width / image.height,
                mode=image.mode, transparency=image.has_transparency_data,
                embedded_profile_sha256=digest(profile) if profile else None,
                declared_source_dpi=image.info.get("dpi"), sha256=digest(raw),
                placement_pt=placement, effective_ppi=metrics(image, placement) if placement else None,
                provenance=provenance)


def check_aspect(image, width, height, where):
    # At most one pixel of horizontal quantization for an integer raster grid.
    require(abs(image.width - image.height * width / height) <= 1 + EPS,
            "image.aspect_ratio", where, image.size, f"{width}:{height}, within 1 horizontal pixel")


def prepare(raw, where, geometry, page_count, pixel_crop=None, *, raster_ppi=None):
    image = open_image(raw, where)
    require(image.mode in {"RGB", "RGBA", "L", "LA", "P"}, "image.mode", where, image.mode,
            "RGB-family, grayscale or indexed artwork", "BLOCKED")
    original_size = image.size
    crop = None
    if pixel_crop is not None:
        require(isinstance(pixel_crop, list) and len(pixel_crop) == 4
                and all(type(value) is int for value in pixel_crop), "image.crop", where,
                pixel_crop, "four integer source pixel edges")
        x0, y0, x1, y1 = pixel_crop
        require(0 <= x0 < x1 <= image.width and 0 <= y0 < y1 <= image.height,
                "image.crop", where, pixel_crop, original_size)
        crop = tuple(pixel_crop)
        image = image.crop(crop)
    require(image.width % page_count == 0, "image.split_grid", where, image.width,
            "raster width divisible by the number of pages, or an explicit source crop")
    require(not image.has_transparency_data or image.convert("RGBA").getchannel("A").getextrema() == (255, 255),
            "image.background_opacity", where, image.mode, "fully opaque background")
    width = image.width // page_count
    check_aspect(image, page_count * geometry.width, geometry.height, where)
    slices = [(i * width, 0, (i + 1) * width, image.height) for i in range(page_count)]
    pages = [image.crop(box).convert("RGB") for box in slices]
    source_ppi = [metrics(page, geometry.media) for page in pages]
    if raster_ppi is not None:
        size = (round(geometry.width * raster_ppi / PT), round(geometry.height * raster_ppi / PT))
        if all(target <= original for target, original in zip(size, pages[0].size)) and size != pages[0].size:
            pages = [page.resize(size, Image.Resampling.LANCZOS) for page in pages]
    return pages, dict(source_pixels=original_size, crop=crop, slice_rects_px=slices,
                       source_effective_ppi=source_ppi,
                       output_pixels=[page.size for page in pages],
                       resampling=pages[0].size != (width, image.height),
                       effective_ppi=[metrics(page, geometry.media) for page in pages])


def composite(background, image, box, geometry, where):
    x0, y0, x1, y1 = box
    check_aspect(image, x1 - x0, y1 - y0, where)
    x, y, right, bottom = (round(x0 * background.width / geometry.width),
                           round(y0 * background.height / geometry.height),
                           round(x1 * background.width / geometry.width),
                           round(y1 * background.height / geometry.height))
    require(right > x and bottom > y, "image.component_grid", where, [x, y, right, bottom],
            "nonzero rectangle on the page raster")
    size = right - x, bottom - y
    overlay = image.convert("RGBA")
    if size != overlay.size:
        overlay = overlay.resize(size, Image.Resampling.LANCZOS)
    background.paste(overlay, (x, y), overlay.getchannel("A"))
    return dict(pixel_box=[x, y, right, bottom], output_pixels=size, resampled=size != image.size,
                output_effective_ppi=metrics(overlay, box))
