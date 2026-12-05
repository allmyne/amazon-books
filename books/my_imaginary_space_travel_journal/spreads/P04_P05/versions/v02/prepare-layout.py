"""Prepare the v02 visual proof raster and editable engine inputs from the approved art edit."""

from copy import deepcopy
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).absolute().parents[6]
if Path.cwd() != ROOT or ROOT.resolve() != ROOT:
    raise SystemExit("Run from the verified physical project root.")
sys.path.insert(0, str(ROOT))

from tools.book_engine.workspace import Sources, digest, json_bytes, write_output

BOOK = "books/my_imaginary_space_travel_journal"
UNIT = f"{BOOK}/spreads/P04_P05"
OLD = f"{UNIT}/versions/v01"
NEW = f"{UNIT}/versions/v02"
BUILD = f"{BOOK}/build/pilot-v02"
DISPLAY = (
    "mission_title", "mission_bubble", "checklist_heading", "manifest_heading",
    "countdown_heading", "liftoff",
)


def png(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def build():
    source = Sources()
    raw = source.read(f"{NEW}/art-original.png")
    with Image.open(BytesIO(raw)) as opened:
        art = opened.convert("RGB")
    width, height = art.size
    target_w, target_h = 3676, 2775
    scale = min(width / target_w, height / target_h)
    cropped_w, cropped_h = round(target_w * scale), round(target_h * scale)
    left, top = (width - cropped_w) // 2, (height - cropped_h) // 2
    crop = (left, top, left + cropped_w, top + cropped_h)
    native = art.crop(crop)
    proof = native.resize((target_w, target_h), Image.Resampling.LANCZOS)
    proof_path = f"{BUILD}/art-visual-proof-300-grid.png"
    write_output(proof_path, png(proof))

    provenance = source.json(f"{NEW}/edit-record.json")
    provenance.update(
        final_source=f"{NEW}/art-original.png", final_source_sha256=digest(raw),
        native_pixels=list(art.size), crop_px=crop,
        native_placed_ppi=[cropped_w / 12.25, cropped_h / 9.25],
        resampled_pixels=[target_w, target_h], resampler="Pillow Lanczos",
        resampling_scope="Visual review raster only; the resampled grid does not add native detail.",
    )
    write_output(f"{NEW}/art-provenance.json", json_bytes(provenance))

    control = Image.new("RGBA", (256, 256))
    ImageDraw.Draw(control).rounded_rectangle((11, 11, 244, 244), radius=52,
                                             outline="#102348", width=26)
    checkbox_path = f"{NEW}/rounded-checkbox.png"
    write_output(checkbox_path, png(control.resize((96, 96), Image.Resampling.LANCZOS)))

    approved = source.json(f"{OLD}/content.json")
    baked = {key: approved["blocks"].pop(key) for key in DISPLAY}
    approved["display_text_in_artwork"] = baked
    approved["approved_label_text"] = {"comms": approved["blocks"]["comms"]}
    approved["blocks"]["comms"] = "Communica-\ntions (test!)"
    write_output(f"{NEW}/content.json", json_bytes(approved))

    layout = deepcopy(source.json(f"{OLD}/layout.json"))
    layout["metadata"].update(title="My Imaginary Space Travel Journal | Pages 4–5 | visual candidate v02",
                              subject="Owner visual review only. See native art resolution in provenance.")
    layout["background"] = {"path": proof_path, "provenance": provenance}
    layout["styles"]["equipment"] = dict(layout["styles"]["body"], weight="bold", line_spacing_pt=15)
    layout["styles"]["orbit"] = dict(layout["styles"]["bubble"], weight="bold")
    settings = source.json(f"{NEW}/placements.json")
    boxes = settings["labels"]
    elements = []
    writing_index = 0
    for item in layout["elements"]:
        block = item.get("block")
        kind = item["kind"]
        if block in DISPLAY:
            continue
        if kind == "checklist":
            for key, box in boxes["equipment"].items():
                elements.append(dict(kind="body", space="page", page=4, block=key,
                                     style="equipment", box=box))
        elif kind == "writing_line":
            item["box"] = settings["writing_lines"][writing_index]
            writing_index += 1
            elements.append(item)
        else:
            item["box"] = boxes[block]
            if block == "orbit":
                item["style"] = "orbit"
            elements.append(item)

    for x, y in settings["checkbox_origins"]:
        elements.append(dict(kind="image", space="page", page=4, box=[x, y, x + 16, y + 16],
                             path=checkbox_path, flatten_to_background=True, allow_resample=True))
    layout["elements"] = elements
    for page, offset in settings["folio_offsets"].items():
        layout["folios"][page]["offset_from_safe_pt"] = offset
        layout["folios"][page]["allow_resample"] = True
    # Manual crop measurements cover the decorative lettering embedded in the raster.
    safe_rects = {4: (45, 45, 405, 621), 5: (36, 45, 396, 621)}
    for measured in settings["illustrated_type"].values():
        page, (left, top, right, bottom) = measured
        x0, y0, x1, y1 = safe_rects[page]
        if not (x0 < left < right < x1 and y0 < top < bottom < y1):
            raise ValueError(f"Illustrated lettering falls outside the page {page} safe rectangle.")
    layout["manual_artwork_text_bounds"] = settings["illustrated_type"]
    write_output(f"{NEW}/layout.json", json_bytes(layout))


if __name__ == "__main__":
    build()
