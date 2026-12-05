"""Refresh a standalone owner dashboard from the book's production tracker and unit briefs."""

import argparse
import base64
import csv
from html import escape
from io import BytesIO
import os
from pathlib import PurePosixPath
import re
from urllib.parse import quote
from uuid import uuid4

from PIL import Image

from .quality import jpeg
from .visual_review import original_raster
from .workspace import (EngineError, Sources, check_entry, components, directory, entry_at,
                        field, require, write_new_file)

STYLE = """
:root { color-scheme: light; font-family: system-ui, sans-serif; color: #172941; background: #eef3f8 }
body { margin: 0 }
header, main { max-width: 74rem; margin: auto; padding: 1.15rem clamp(1rem, 3vw, 2.7rem) }
header { background: #172941; color: #fff; max-width: none }
header > div { max-width: 74rem; margin: auto }
h1 { margin: 0; font-size: clamp(1.7rem, 4vw, 2.6rem) }
header p { color: #deebf6 }
header a { color: #ffd78a }
a { color: #1452a0 }
nav { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1rem 0 1.4rem }
nav a { padding: .38rem .55rem; background: #fff; border: 1px solid #ccd9e9; border-radius: .4rem }
article { background: #fff; padding: 1.1rem 1.25rem; border: 1px solid #ccd9e9; border-radius: .8rem;
          margin: 0 0 .85rem; scroll-margin-top: 1rem }
h2 { margin: 0 0 .55rem; font-size: 1.23rem }
h2 span { color: #4a637c; font-size: .9rem; margin-right: .4rem }
article p { margin: .55rem 0 }
.meta { display: grid; grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr)); gap: .6rem; margin: .85rem 0 }
.meta div { padding: .5rem .65rem; background: #f0f5fa; border-radius: .35rem }
dt { color: #465e78; font-size: .78rem; font-weight: 650 }
dd { margin: .2rem 0 0; font-size: .9rem }
.reference { float: right; margin: 0 0 .5rem 1rem; text-align: center; font-size: .78rem }
img { display: block; max-width: 7rem; max-height: 6rem; object-fit: contain; margin: 0 auto .25rem }
.controls { display: flex; flex-wrap: wrap; align-items: center; gap: .75rem; clear: both }
button { font: inherit; background: #164b8a; color: white; border: 0; border-radius: .4rem; padding: .45rem .7rem;
         cursor: pointer }
a:focus-visible, button:focus-visible, textarea:focus-visible { outline: 3px solid #d16812; outline-offset: 3px }
textarea { width: 100%; min-height: 9rem; padding: .55rem; box-sizing: border-box; margin-top: .5rem; font: inherit }
details { margin-top: .65rem }
summary { cursor: pointer }
"""
SCRIPT = """
async function copyPrompt(button) {
    const card = button.closest('article');
    const prompt = card.querySelector('textarea');
    const status = card.querySelector('output');
    try {
        await navigator.clipboard.writeText(prompt.value);
        status.textContent = 'Copied';
    } catch {
        card.querySelector('details').open = true;
        prompt.focus();
        prompt.select();
        status.textContent = 'Prompt selected for copying';
        try {
            if (document.execCommand('copy')) status.textContent = 'Copied';
        } catch {
            // The text remains selected for keyboard copying.
        }
    }
}
"""


def page_label(pages):
    return "–".join(map(str, pages))


def safe_link(href, label):
    components(href)
    return f'<a href="{quote(href, safe="/")}">{escape(label)}</a>'


def friendly(value):
    known = {
        "pending_regeneration": "Brief ready · production pending",
        "revision_03_unapproved_draft_preserved_for_unit_session": "Unapproved draft v03 preserved",
        "v03_pending_owner_feedback": "v03 awaiting owner feedback",
        "draft_preflight_pass_final_print_pending": "Draft preflight passed · final print pending",
        "BLOCKED": "Blocked",
        "not_run": "Pending · checks have not run",
        "missing": "No historical artwork recovered",
    }
    return escape(known.get(value, value.replace("_", " ").capitalize()))


def read_text(sources, book, relative):
    components(relative)
    return sources.read(f"{book}/{relative}").decode("utf-8")


def thumbnail(sources, book, mapping, inventory):
    if not mapping:
        return ""
    components(mapping)
    config = sources.json(f"{book}/{mapping}")
    originals = config["originals"]
    entry = originals.get("spread.png") or next(iter(originals.values()))
    raw, _ = original_raster(sources, entry, inventory, len(entry.get("pdf_pages", [0])), dpi=40)
    with Image.open(BytesIO(raw)) as opened:
        image = opened.convert("RGB")
        image.thumbnail((220, 148), Image.Resampling.LANCZOS)
        encoded = base64.b64encode(jpeg(image, 75, subsampling=2).getvalue()).decode("ascii")
    return f'<img src="data:image/jpeg;base64,{encoded}" alt="Historical reference thumbnail">'


def get_units(sources, book):
    components(book)
    spec = sources.json(f"{book}/book_config.yaml")
    tracker = sources.json(f"{book}/production_status.yaml")
    units = field(tracker, "units", book, dict)
    ordered = []
    for unit, record in units.items():
        pages = field(record, "pages", unit, list)
        valid = (len(pages) in {1, 2} and all(type(page) is int and page > 0 for page in pages)
                 and (len(pages) == 1 or (pages[0] % 2 == 0 and pages[1] == pages[0] + 1)))
        require(valid, "dashboard.pages", unit, pages, "one physical page or an even–odd spread")
        expected = "_".join(f"P{page:02}" for page in pages)
        require(unit == expected, "dashboard.unit", unit, unit, expected)
        ordered.append((unit, record))
    ordered.sort(key=lambda item: item[1]["pages"][0])
    all_pages = [page for _, record in ordered for page in record["pages"]]
    require(all_pages == list(range(1, spec["interior_pages"] + 1)), "dashboard.coverage",
            book, all_pages, "all edition pages exactly once in reading order")
    return spec["title"], all_pages, ordered


def render_dashboard(book):
    sources = Sources()
    title, pages, units = get_units(sources, book)
    rows = csv.DictReader(read_text(sources, book, "sources/asset_inventory.csv").splitlines())
    inventory = {row["repository_destination"]: row["sha256"] for row in rows}
    cards, nav = [], []
    for unit, record in units:
        folder = f"spreads/{unit}"
        prompt_path = f"{folder}/startup-prompt.txt"
        brief_path = f"{folder}/production-brief.md"
        prompt = read_text(sources, book, prompt_path).strip()
        require(f"Produce {unit} (" in prompt and f"/{brief_path}" in prompt,
                "dashboard.prompt_unit", prompt_path, prompt, unit)
        brief = read_text(sources, book, brief_path)
        matches = re.search(r"^## Owner decisions\n\n(.+?)\n\n## ", brief, re.M | re.S)
        require(matches is not None, "dashboard.decisions", brief_path, "missing or empty",
                "a populated Owner decisions section")
        decisions = " ".join(matches.group(1).split())
        reference = safe_link(record["reference_inventory"], "Reference inventory")
        thumb = thumbnail(sources, book, record.get("historical_comparison_inputs"), inventory)
        visual = f'<figure class="reference">{thumb}<figcaption>{reference}</figcaption></figure>' if thumb else reference
        draft_path = record.get("latest_draft_pdf") or record.get("pilot_candidate_pdf")
        draft = safe_link(draft_path, "Open latest draft PDF") if draft_path else "No draft candidate"
        facts = {
            "Production": record["production"],
            "Creative approval": record.get("creative_approval", "pending"),
            "Technical validation": record.get("technical_validation", "not_run"),
            "Independent review": record["independent_review"],
            "Final owner approval": record["owner_approval"],
        }
        definition = "".join(f"<div><dt>{escape(label)}</dt><dd>{friendly(value)}</dd></div>"
                             for label, value in facts.items())
        span = page_label(record["pages"])
        nav.append(f'<a href="#{unit}" aria-label="Pages {span}">{span}</a>')
        cards.append(f"""<article id="{unit}">{visual}
<h2><span>{span}</span>{escape(record['title'])}</h2>
<p>{friendly(record['legacy_visual'])} · {draft}</p>
<dl class="meta">{definition}</dl>
<p><strong>Owner decisions</strong> {escape(decisions)}</p>
<div class="controls">{safe_link(brief_path, "Production brief")}
<button type="button" onclick="copyPrompt(this)">Copy startup prompt</button>
{safe_link(prompt_path, "Open prompt text")}<output aria-live="polite"></output></div>
<details><summary>Read startup prompt</summary>
<textarea readonly aria-label="Startup prompt for {unit}">{escape(prompt)}</textarea></details></article>""")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Production dashboard</title><style>{STYLE}</style></head>
<body><header><div><h1>{escape(title)}</h1>
<p>Production dashboard · {len(pages)} pages · {len(units)} production units</p>
<p>Select a unit, copy its prompt, and open a separate Work conversation. <a href="production-guide.md">Production guide</a></p>
</div></header><main><nav aria-label="Jump to pages">{''.join(nav)}</nav>
{chr(10).join(cards)}</main><script>{SCRIPT}</script></body></html>
""".encode()


def refresh(book):
    data = render_dashboard(book)
    destination = f"{book}/production-dashboard.html"
    parts = components(destination)
    leaf = parts[-1]
    with directory(parts[:-1], destination) as parent:
        existing = entry_at(parent, leaf, destination)
        if existing is not None:
            check_entry(existing, "file", destination)
        temp = f".dashboard-{uuid4().hex}.tmp"
        write_new_file(parent, temp, data)
        try:
            os.replace(temp, leaf, src_dir_fd=parent, dst_dir_fd=parent)
        finally:
            if entry_at(parent, temp, destination) is not None:
                os.unlink(temp, dir_fd=parent)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("book", help="Repository-relative book folder")
    args = parser.parse_args()
    try:
        print(refresh(args.book))
    except EngineError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
