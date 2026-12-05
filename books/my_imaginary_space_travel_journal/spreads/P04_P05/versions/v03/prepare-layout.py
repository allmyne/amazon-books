"""Reassemble revision 03 at native resolution while retaining the exact v02 page 4 pixels."""

import argparse
from io import BytesIO
from pathlib import Path
import math
import sys

from PIL import Image

ROOT = Path(__file__).absolute().parents[6]
if ROOT != Path.cwd() or ROOT.resolve() != ROOT:
    raise SystemExit("Run from the physical project root.")
sys.path.insert(0, str(ROOT))

from tools.book_engine.workspace import EngineError, Sources, digest, json_bytes, require, write_output

BOOK = "books/my_imaginary_space_travel_journal"
UNIT = f"{BOOK}/spreads/P04_P05"
OLD = f"{UNIT}/versions/v02"
NEW = f"{UNIT}/versions/v03"
BUILD = f"{BOOK}/build/pilot-v03"

source = Sources()

def load_art(path):
    raw = source.read(path)
    with Image.open(BytesIO(raw)) as opened:
        return opened.convert("RGB"), digest(raw)


def prepare(*, raster_only=False):
    left_path = f"{OLD}/art-original.png"
    right_path = f"{NEW}/page-5-edit-native.png"
    left, left_hash = load_art(left_path)
    right, right_hash = load_art(right_path)
    if left.size != right.size or left.size != (1448, 1086):
        raise SystemExit(f"Unexpected native grids: {left.size} and {right.size}")
    crop = (4, 0, 1442, 1086)
    left = left.crop(crop)
    right = right.crop(crop)
    seam, blend = left.width // 2, 50
    height = left.height
    result = left.copy()
    result.paste(right.crop((seam + blend, 0, right.width, height)), (seam + blend, 0))
    strip = (seam, 0, seam + blend, height)
    ramp = Image.frombytes("L", (blend, 1),
                           bytes(round(255 * (1 - math.cos(math.pi * x / (blend - 1))) / 2)
                                 for x in range(blend)))
    result.paste(Image.composite(right.crop(strip), left.crop(strip), ramp.resize((blend, height))),
                 (seam, 0))
    if result.crop((0, 0, seam, height)).tobytes() != left.crop((0, 0, seam, height)).tobytes():
        raise AssertionError("Page 4 raster must match revision 02 exactly.")
    draft_raster = f"{BUILD}/draft-panorama-native.png"
    buffer = BytesIO()
    result.save(buffer, "PNG")
    working = buffer.getvalue()
    if raster_only:
        archive = source.json(f"{NEW}/creative-draft/manifest.json")
        expected = archive["sources"][draft_raster]
        require(digest(working) == expected, "pilot.raster_digest", draft_raster,
                digest(working), expected, "BLOCKED")
        try:
            existing = source.read(draft_raster)
        except EngineError as error:
            if error.finding["rule"] != "input.exists":
                raise
            write_output(draft_raster, working)
        else:
            require(digest(existing) == expected, "pilot.raster_digest", draft_raster,
                    digest(existing), expected, "BLOCKED")
        return
    write_output(draft_raster, working)
    provenance = {
        "page_4": {"path": left_path, "sha256": left_hash, "native_pixels": [1448, 1086]},
        "page_5": {"path": right_path, "sha256": right_hash, "native_pixels": [1448, 1086]},
        "page_5_before_gutter_retouch": {
            "path": f"{NEW}/page-5-edit-first-native.png",
            "sha256": digest(source.read(f"{NEW}/page-5-edit-first-native.png")),
        },
        "recovered_page_5_direction_sha256": digest(source.read(
            f"{BOOK}/book_bible/references/panoramic-design/Pages_04-05_Panoramic_Master_SafeLayout_Review.png")),
        "prompts": {name: digest(source.read(f"{NEW}/{name}")) for name in
                    ("page-5-generation-prompt.txt", "page-5-gutter-retouch.txt")},
        "crop_px": crop, "blend_strip_px": strip, "native_placed_ppi": [1438 / 12.25, 1086 / 9.25],
        "working_pixels": [1438, 1086], "resampled": False,
        "method": "Exact v02 left pixels; v03 right artwork; blend restricted to the right half of the gutter.",
    }
    write_output(f"{NEW}/art-provenance.json", json_bytes(provenance))

    content = source.json(f"{OLD}/content.json")
    content["blocks"]["comms"] = content.pop("approved_label_text")["comms"]
    content["blocks"].pop("prelaunch")
    for key in ("three", "two", "one"):
        content["blocks"].pop(key)
    content["display_text_in_artwork"].update({
        "three": "3 — Check the rocket!", "two": "2 — Buckle up!", "one": "1 — Blast off!",
    })
    write_output(f"{NEW}/content.json", json_bytes(content))

    layout = source.json(f"{OLD}/layout.json")
    layout["metadata"].update(title="My Imaginary Space Travel Journal | visual candidate v03",
                              subject="Lightweight creative review of pages 4–5")
    layout["background"] = {"path": draft_raster, "provenance": provenance}
    layout["styles"]["comms_unsplit"] = dict(layout["styles"]["equipment"],
                                             weight="regular", tracking_pt=-0.9)
    layout["styles"]["folio"] = dict(layout["styles"]["folio"], size_pt=18)
    layout["elements"] = [element for element in layout["elements"]
                          if element.get("block") not in {"prelaunch", "one", "two", "three"}]
    for element in layout["elements"]:
        if element.get("block") == "comms":
            element.update(box=[286, 401, 396, 436], style="comms_unsplit")
        if element.get("block") == "orbit":
            element["box"] = [174, 483, 359, 506]
    layout["manual_artwork_text_bounds"].update({
        "countdown_heading": [5, [160, 62, 373, 144]],
        "three": [5, [164, 184, 389, 226]],
        "two": [5, [168, 238, 366, 282]],
        "one": [5, [166, 293, 366, 339]],
        "liftoff": [5, [185, 396, 367, 461]],
    })
    for page, offset in (("4", [6, 55]), ("5", [12, 26])):
        layout["folios"][page].update(size_pt=[39.6, 36.3], offset_from_safe_pt=offset,
                                       numeral_box_pt=[3.7, 2.9, 32.2, 27.7])
    write_output(f"{NEW}/layout.json", json_bytes(layout))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raster-only", action="store_true",
                        help="Verify or rebuild the ignored panorama without editing versioned v03 sources")
    prepare(raster_only=parser.parse_args().raster_only)
