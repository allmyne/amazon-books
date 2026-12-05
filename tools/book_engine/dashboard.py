"""Refresh a standalone owner dashboard from the book's production tracker and unit briefs."""

import argparse
import csv
from collections import defaultdict
from datetime import datetime, timezone
from html import escape
import json
import os
import posixpath
from pathlib import PurePosixPath
import re
from urllib.parse import unquote, urlsplit
from uuid import uuid4

from .dashboard_markdown import render_markdown
from .dashboard_media import artwork_preview, candidate_review
from .workspace import (EngineError, Sources, check_entry, components, directory, entry_at,
                        digest, field, path, require, write_new_file)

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
.unit-body { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); gap: 1.15rem }
.preview-list:empty { display: none }
.unit-body:has(.preview-list:empty) { grid-template-columns: 1fr }
figure { margin: 0 0 .85rem; text-align: center }
.preview { display: block; background: #e9f0f7; border-radius: .45rem; padding: .5rem }
img { display: block; max-width: 100%; max-height: 24rem; width: auto; height: auto;
      object-fit: contain; margin: auto }
figcaption { margin-top: .35rem; font-size: .86rem; font-weight: 650 }
.archive ul { overflow-wrap: anywhere; padding-left: 1.3rem }
.document pre { white-space: pre-wrap; overflow-wrap: anywhere; max-height: 16rem; overflow: auto;
               margin: .45rem 0; padding: .65rem; background: #f0f5fa; font: inherit; font-size: .9rem }
.prompt { border-top: 1px solid #d5e0ec; padding-top: .65rem }
.prompt > output { margin-left: .5rem; font-size: .85rem }
@media (max-width: 660px) { .unit-body { grid-template-columns: 1fr } }
.controls { display: flex; flex-wrap: wrap; align-items: center; gap: .75rem; clear: both }
button { font: inherit; background: #164b8a; color: white; border: 0; border-radius: .4rem; padding: .45rem .7rem;
         cursor: pointer }
a:focus-visible, button:focus-visible, textarea:focus-visible { outline: 3px solid #d16812; outline-offset: 3px }
textarea { width: 100%; min-height: 9rem; padding: .55rem; box-sizing: border-box; margin-top: .5rem; font: inherit }
details { margin-top: .65rem }
summary { cursor: pointer }
.document { line-height: 1.55 }
.document h3, .document h4 { margin: .8rem 0 .35rem }
.document li p { margin: .25rem 0 }
.table-wrap { overflow-x: auto }
table { border-collapse: collapse; width: 100%; font-size: .9rem }
th, td { border: 1px solid #d5e0ec; padding: .35rem .5rem; text-align: left; vertical-align: top }
th { background: #e9f0f7 }
blockquote { border-left: 3px solid #8da6c1; margin: .5rem 0; padding-left: .7rem }
.gallery, .pdf-review { display: grid; grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr)); gap: .55rem }
.gallery img { max-height: 8rem }
.pdf-review img { max-height: 15rem }
.artwork summary { list-style: none }
.artwork summary span, .artwork summary small { display: block; overflow-wrap: anywhere }
.artwork[open] { position: fixed; z-index: 4; inset: .75rem; background: #fff; padding: .75rem;
                 border: 1px solid #aebed0; border-radius: .65rem; overflow: auto; box-shadow: 0 0 0 100vmax #172941a6 }
.artwork[open] .preview img { max-height: none }
.artwork[open] summary::before { content: "Close preview"; display: block; text-align: right; padding-bottom: .35rem }
.artwork code, .records code { overflow-wrap: anywhere }
.shared { margin-bottom: 1rem }
"""
SCRIPT = """
function revealSection() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target) return;
    for (let item = target; item; item = item.parentElement) {
        if (item.tagName === 'DETAILS') item.open = true;
    }
    target.scrollIntoView();
}
window.addEventListener('hashchange', revealSection);
document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && link.hash === location.hash) revealSection();
});
if (location.hash) revealSection();

async function copyPrompt(button) {
    const block = button.closest('.prompt');
    const prompt = block.querySelector('textarea');
    const status = block.querySelector('output');
    try {
        await navigator.clipboard.writeText(prompt.value);
        status.textContent = 'Copied';
    } catch {
        block.open = true;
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


def section_link(anchor, label):
    return f'<a href="#{escape(anchor, quote=True)}">{escape(label)}</a>'


def anchor_for(relative):
    return "record-" + digest(relative.encode())[:16]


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
    fallback = value.replace("_", " ")
    return escape(known.get(value, fallback[:1].upper() + fallback[1:]))


def read_text(sources, book, relative):
    components(relative)
    return sources.read(posixpath.join(book, relative)).decode("utf-8-sig")


def archive_index(sources, book, tracker):
    rows = csv.DictReader(read_text(sources, book, "sources/asset_inventory.csv").splitlines())
    checksums = {}
    proofs, illustrations, recovery_notes = defaultdict(dict), defaultdict(dict), {}
    prefix = f"{book}/"
    for row in rows:
        destination = row["repository_destination"]
        checksums[destination] = row["sha256"]
        if row["file_type"] == "PDF" and destination.startswith(prefix):
            proofs[row["book_pages"]][destination.removeprefix(prefix)] = row["original_filename"]
    incremental = tracker.get("incremental_recovery", {}).get("asset_inventory")
    if incremental:
        for row in csv.DictReader(read_text(sources, book, incremental).splitlines()):
            destination = row["destination"]
            if not destination.startswith(prefix):
                continue
            unit = row["unit"].split()[0]
            relative = destination.removeprefix(prefix)
            checksums[destination] = row["sha256"]
            if row["kind"] == "historical PDF proof":
                proofs[unit][relative] = row["filename"]
            elif row["kind"] in {"historical illustration or intermediate", "historical reference artwork"}:
                illustrations[unit].setdefault(row["sha256"], (relative, row["filename"]))
            elif row["kind"] == "historical documentation" and row["filename"] == "recovery_notes.md":
                recovery_notes[unit] = relative
    return checksums, proofs, illustrations, recovery_notes


def preview_list(sources, book, record, draft, approved, checksums):
    featured = {}
    latest = record.get("latest_identifiable_illustration")
    if draft:
        featured[draft] = "Current draft · see approval status"
    if latest:
        featured.setdefault(latest, record.get("latest_illustration_label", "Latest identifiable illustration"))
    if not featured:
        historical = record.get("identifiable_historical_reference")
        mapping = record.get("historical_comparison_inputs")
        if not historical and mapping:
            config = sources.json(f"{book}/{mapping}")
            originals = config["originals"]
            entry = originals.get("spread.png") or next(iter(originals.values()))
            prefix = f"{book}/"
            require(entry["path"].startswith(prefix), "dashboard.reference_path", mapping,
                    entry["path"], "a reference inside the book")
            historical = entry["path"].removeprefix(prefix)
        if historical:
            featured[historical] = "Historical reference"
    if approved:
        featured.setdefault(approved, "Latest artistically approved artwork")
    return "".join(artwork_preview(sources, book, relative, label, checksums,
                                   anchor=anchor_for(relative))
                   for relative, label in featured.items()), set(featured)


def prompt_block(label, prompt, unit, *, anchor=None):
    identifier = f' id="{escape(anchor)}"' if anchor else ""
    return f"""<details class="prompt"{identifier}>
<summary>{label} prompt · copy</summary>
<textarea readonly aria-label="{label} prompt for {unit}">{escape(prompt)}</textarea>
<button type="button" onclick="copyPrompt(this)">Copy {label.lower()} prompt</button>
<output aria-live="polite">Select and copy the text if needed.</output>
</details>"""


def unit_records(sources, book, folder, record, recovery_notes):
    editorial = record.get("current_editorial_text") or record["source_notes"]
    illustration = record.get("current_illustration_prompt") or f"{folder}/illustration_prompt.md"
    docs = {
        f"{folder}/production-brief.md": "Production brief",
        editorial: "Editorial text and evidence",
        illustration: "Illustration prompt",
        f"{folder}/requirements.md": "Production requirements",
        record["reference_inventory"]: "Reference notes and historical evidence",
    }
    docs.setdefault(f"{folder}/illustration_prompt.md", "Consolidated and historical prompt evidence")
    if recovery_notes:
        docs[recovery_notes] = "Recovered editorial copy and creative feedback"
    for key, label in (
        ("owner_feedback", "Latest owner feedback"),
        ("revision_history", "Revision history"),
        ("artistic_approval_evidence", "Artistic approval record"),
        ("technical_review_record", "Technical review evidence"),
        ("final_approval_record", "Final owner approval evidence"),
    ):
        if (relative := record.get(key)) and not relative.endswith("/"):
            docs.setdefault(relative, label)
    revision_artwork = {}
    prefix = f"{book}/{folder}/versions/"
    art_path = re.compile(r'"(' + re.escape(prefix) + r'[^"]+?\.(?:png|jpe?g|webp))"', re.I)
    for category in ("versions", "reviews", "approved"):
        root = path(f"{book}/{folder}/{category}", kind="dir")
        for directory, children, names in os.walk(root, followlinks=False):
            children.sort()
            for name in sorted(names):
                tail = (PurePosixPath(directory) / name).relative_to(root)
                relative = f"{folder}/{category}/{tail}"
                if category == "versions" and name == "layout.json":
                    provenance = sources.json(f"{book}/{relative}").get("background", {}).get("provenance", {})
                    for filename in art_path.findall(json.dumps(provenance, ensure_ascii=False)):
                        revision, *_, leaf = filename.removeprefix(prefix).split("/")
                        revision_artwork[filename.removeprefix(f"{book}/")] = f"{revision} · {leaf}"
                historical = name.endswith(".md") or (name.endswith(".txt") and
                             any(term in name for term in ("prompt", "retouch", "feedback", "review")))
                historical |= name.endswith(".json") and any(
                    term in name for term in ("assessment", "edit-record", "review", "approval"))
                if historical:
                    docs.setdefault(relative, relative.removeprefix(f"{folder}/"))
    return docs, revision_artwork


def rendered_document(sources, book, relative, label, targets, extra=""):
    text = read_text(sources, book, relative).strip()

    def resolve(location):
        try:
            url = urlsplit(location)
        except ValueError:
            return None
        if url.scheme or url.netloc or not url.path:
            return None
        destination = posixpath.normpath(posixpath.join(posixpath.dirname(relative), unquote(url.path)))
        target = targets.get(destination)
        return f"#{target}" if target else None

    formatted = render_markdown(text, resolve) if relative.endswith(".md") else f"<pre>{escape(text)}</pre>"
    return f"""<details class="document" id="{anchor_for(relative)}"><summary>{escape(label)}</summary>
{formatted}{extra}</details>"""


def management_section(sources, book, book_targets):
    docs = {
        "STUDIO_MANAGEMENT.md": "Studio status, operating model and investigations",
        "ROADMAP.md": "Completed milestones, priorities and owner decisions",
        "management/history.md": "Historical assignments and verification",
    }
    directory = "management/requests"
    requests = {}
    for entry in sorted(path(directory, kind="dir").glob("*.md")):
        relative = f"{directory}/{entry.name}"
        title = read_text(sources, "", relative).splitlines()[0].lstrip("# ")
        requests[relative] = title
    targets = {f"{book}/{relative}": anchor for relative, anchor in book_targets.items()}
    targets.update({relative: anchor_for(relative) for relative in docs | requests})
    targets["management/startup-prompt.txt"] = "management-startup"
    records = "".join(rendered_document(sources, "", relative, label, targets) for relative, label in docs.items())
    originals = "".join(rendered_document(sources, "", relative, label, targets)
                        for relative, label in requests.items())
    startup = prompt_block("Management startup", read_text(sources, "", "management/startup-prompt.txt").strip(),
                           "Studio Management", anchor="management-startup")
    return f"""<details class="shared" id="studio-management"><summary>Studio Management</summary>
{startup}{records}
<details><summary>Archived owner requests</summary>
<p>Historical evidence. Use the current studio rules and authorizations for new work.</p>
{originals}</details>
</details>"""


def record_details(sources, book, docs, record, brief, targets, unit):
    editorial = record.get("current_editorial_text") or record["source_notes"]
    illustration = record.get("current_illustration_prompt") or next(
        item for item, label in docs.items() if label == "Illustration prompt")
    proposal = ""
    if not record.get("current_editorial_text"):
        proposed = re.search(r"^## Proposed copy for owner review\n\n(.+?)(?=^## |\Z)", brief, re.M | re.S)
        if proposed:
            proposal = "<h4>Proposed copy from the production brief</h4>" + render_markdown(proposed[1])
    blocks = []
    for relative, label in docs.items():
        extra = proposal if relative == editorial else ""
        if relative == illustration:
            extra += prompt_block("Illustration", read_text(sources, book, relative).strip(), unit)
        blocks.append(rendered_document(sources, book, relative, label, targets, extra))
    shortcuts = []
    for key, label in (("owner_feedback", "Latest owner feedback"), ("revision_history", "Revision history")):
        if (relative := record.get(key)) in docs:
            shortcuts.append(section_link(anchor_for(relative), label))
    links = f'<p>{" · ".join(shortcuts)}</p>' if shortcuts else ""
    return (f'<details class="records" id="records-{unit}"><summary>Editorial, prompts and production records</summary>'
            + links + "".join(blocks) + "</details>")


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


def render_dashboard(book, generated_at, *, sources=None):
    sources = sources or Sources()
    title, pages, units = get_units(sources, book)
    tracker = sources.json(f"{book}/production_status.yaml")
    checksums, proofs, illustrations, recovery_notes = archive_index(sources, book, tracker)
    shared_docs = {
        "production-guide.md": "Production guide",
        "book_bible/character_bible.md": "Character reference guide",
        "book_bible/style_guide.md": "Visual style and composition",
        "book_bible/content_rules.md": "Editorial requirements",
        "book_bible/layout_rules.yaml": "Layout and safe-area requirements",
        "decisions.md": "Historical book decisions",
    }
    records_by_unit = {
        unit: unit_records(sources, book, f"spreads/{unit}", record, recovery_notes.get(unit))
        for unit, record in units
    }
    targets = {relative: anchor_for(relative) for relative in shared_docs}
    for docs, _ in records_by_unit.values():
        targets.update({relative: anchor_for(relative) for relative in docs})
    character = next((name.removeprefix(f"{book}/") for name in checksums
                      if "/book_bible/references/character/" in name and name.lower().endswith(".png")), None)
    if character:
        targets[character] = "character-art"
    master = artwork_preview(sources, book, character, "Page 3 · master character artwork", checksums,
                             anchor="character-art") if character else ""
    shared = (f'<details class="shared" id="studio-reference"><summary>Book requirements and character reference</summary>'
              f'{master}' + "".join(rendered_document(sources, book, relative, label, targets)
                                     for relative, label in shared_docs.items()) + "</details>")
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
        reference = section_link(f"gallery-{unit}", "Revision and artwork history")
        draft_path = record.get("latest_draft_pdf") or record.get("pilot_candidate_pdf")
        approved = record.get("artistically_approved_artwork")
        approval_evidence = record.get("artistic_approval_evidence")
        require(bool(approved) == bool(approval_evidence), "dashboard.approval_evidence",
                unit, approved, "an exact approved artwork path and its approval record")
        artistic = (section_link(anchor_for(approved), "Approved artwork") + " · " +
                    section_link(anchor_for(approval_evidence), "Approval record")) if approved else "No exact artwork approval recorded"
        visuals, featured = preview_list(sources, book, record, draft_path, approved, checksums)
        history = proofs[unit]
        gallery_items = dict(illustrations[unit].values())
        gallery_items.update(history)
        documents, revision_artwork = records_by_unit[unit]
        gallery_items.update(revision_artwork)
        gallery_items = {relative: label for relative, label in gallery_items.items() if relative not in featured}
        gallery = "".join(artwork_preview(sources, book, relative, label, checksums, small=True)
                          for relative, label in sorted(gallery_items.items()))
        featured_proofs = [label for relative, label in history.items() if relative in featured]
        proof_note = f"<p>Shown in the main preview: {escape(', '.join(featured_proofs))}</p>" if featured_proofs else ""
        review = candidate_review(sources, book, draft_path, record["pages"]) if draft_path else ""
        disposition = record.get("recovered_artwork_disposition", "")
        update = record.get("last_material_update", "Date not recorded")
        if note := record.get("last_material_update_note"):
            update += f" · {note}"
        facts = {
            "Production": record["production"],
            "Latest revision": record.get("latest_revision", "No revision recorded"),
            "Last material update": update,
            "Creative approval": record.get("creative_approval", "pending"),
            "Technical validation": record.get("technical_validation", "not_run"),
            "Independent review": record["independent_review"],
            "Final owner approval": record["owner_approval"],
        }
        definition = "".join(f"<div><dt>{escape(label)}</dt><dd>{friendly(value)}</dd></div>"
                             for label, value in facts.items())
        span = page_label(record["pages"])
        nav.append(f'<a href="#{unit}" aria-label="Pages {span}">{span}</a>')
        prompts = prompt_block("Startup", prompt, unit)
        if resume := record.get("resume_prompt"):
            prompts += prompt_block("Resume", read_text(sources, book, resume).strip(), unit)
        draft = " · " + section_link(f"review-{record['pages'][0]}", "Candidate PDF review") if draft_path else ""
        corrections = record.get("outstanding_corrections", "No candidate-specific corrections recorded.")
        cards.append(f"""<article id="{unit}">
<h2><span>{span}</span>{escape(record['title'])}</h2>
<div class="unit-body">
<div class="preview-list">{visuals}</div>
<div>
<p>{friendly(record['legacy_visual'])}</p>
<dl class="meta">{definition}</dl>
<p><strong>Latest artistically approved artwork</strong> {artistic}</p>
<p><strong>Outstanding corrections</strong> {escape(corrections)}</p>
<p><strong>Owner decisions</strong> {escape(decisions)}</p>
<div class="controls">{section_link(anchor_for(brief_path), "Production brief")} · {reference}{draft}</div>
<details class="archive" id="gallery-{unit}"><summary>Recovered illustrations ({len(illustrations[unit])}) · Historical PDF proofs ({len(history)})</summary>
{f"<p>{escape(disposition)}</p>" if disposition else ""}{proof_note}
<div class="gallery">{gallery}</div>
</details>
{review}
{record_details(sources, book, documents, record, brief, targets, unit)}
{prompts}
</div></div></article>""")
    stamp = generated_at.isoformat(timespec="seconds")
    date = generated_at.strftime("%Y-%m-%d %H:%M:%S UTC")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Production dashboard</title><style>{STYLE}</style></head>
<body><header><div><h1>{escape(title)}</h1>
<p>Production dashboard · {len(pages)} pages · {len(units)} production units</p>
<p>Last regenerated <time datetime="{stamp}">{date}</time> · {section_link(anchor_for("production-guide.md"), "Production guide")} · {section_link("studio-management", "Studio Management")}</p>
</div></header><main>{management_section(sources, book, targets)}<nav aria-label="Jump to pages">{''.join(nav)}</nav>
{shared}
{chr(10).join(cards)}</main><script>{SCRIPT}</script></body></html>
""".encode()


def check(book):
    destination = f"{book}/production-dashboard.html"
    sources = Sources()
    data = sources.read(destination)
    stamp = re.search(rb'<time datetime="([^"]+)">', data)
    require(stamp is not None, "dashboard.stale", destination, "missing timestamp", "regenerate the dashboard")
    try:
        generated_at = datetime.fromisoformat(stamp[1].decode("ascii"))
    except ValueError as exc:
        raise EngineError("dashboard.stale", destination, "invalid timestamp", "regenerate the dashboard") from exc
    require(generated_at.utcoffset() == timezone.utc.utcoffset(None), "dashboard.timestamp",
            destination, str(generated_at), "a UTC timestamp")
    require(data == render_dashboard(book, generated_at, sources=sources), "dashboard.stale",
            destination, "generated output differs from current inputs", "regenerate the dashboard")
    return destination


def refresh(book):
    data = render_dashboard(book, datetime.now(timezone.utc))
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
    parser.add_argument("--check", action="store_true", help="Verify the saved dashboard against current inputs")
    args = parser.parse_args()
    try:
        operation = check if args.check else refresh
        print(operation(args.book))
    except EngineError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
