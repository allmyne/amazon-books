"""Studio raster and compression policies, separate from the edition's print geometry."""

from io import BytesIO

from .workspace import digest, field, require

QUALITY_PATH = "standards/production_quality.json"
REVIEW_RANGES = {"draft": (100, 149), "detailed-review": (150, 200)}


def load_quality(sources, name=None):
    spec = sources.json(QUALITY_PATH)
    if name is None:
        name = field(spec, "default", QUALITY_PATH, str)
        require(name in REVIEW_RANGES, "quality.default", QUALITY_PATH, name,
                "a review mode as the default; final-print requires explicit selection")
    modes = field(spec, "modes", QUALITY_PATH, dict)
    require(name in {*REVIEW_RANGES, "final-print"}, "quality.mode", QUALITY_PATH, name,
            "draft, detailed-review or final-print")
    options = field(modes, name, QUALITY_PATH, dict)
    ppi = options.get("raster_ppi")
    compression = options.get("jpeg_quality")
    target = options.get("comparison_target_mb")
    if name == "final-print":
        require(ppi is None and compression is None and target is None, "quality.print_policy",
                QUALITY_PATH, options, "no review downsampling or JPEG recompression in final-print")
    else:
        low, high = REVIEW_RANGES[name]
        require(type(ppi) is int and low <= ppi <= high and type(compression) is int
                and 1 <= compression <= 100, "quality.review_policy", QUALITY_PATH, options,
                f"integer PPI {low}–{high} and JPEG quality 1–100")
        require(isinstance(target, list) and len(target) == 2 and
                all(type(item) in {int, float} and 0 < item < float("inf") for item in target)
                and target[0] <= target[1], "quality.comparison_budget", QUALITY_PATH, target,
                "positive ordered lower and upper file-size targets in MB")
    return dict(mode=name, raster_ppi=ppi, jpeg_quality=compression, comparison_target_mb=target)


def recorded_quality(sources, manifest, where):
    quality = manifest.get("production_quality")
    if quality is None:  # Existing bundles remain usable as historical previews.
        return None
    name = field(quality, "mode", where, str)
    expected = load_quality(sources, name)
    require(quality == expected and manifest["sources"].get(QUALITY_PATH) ==
            digest(sources.read(QUALITY_PATH)), "quality.policy_digest", where, quality,
            "the recorded, current studio quality settings", "BLOCKED")
    return quality


def review_mode(quality):
    return quality is not None and quality["mode"] != "final-print"


def jpeg(image, quality, *, subsampling=0):
    buffer = BytesIO()
    image.convert("RGB").save(buffer, format="JPEG", quality=quality, optimize=True, subsampling=subsampling)
    buffer.seek(0)
    return buffer
