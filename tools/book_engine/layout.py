"""Translate a unit's editable content and placement instructions into page plans."""

from .geometry import EPS, contains, number, rectangle
from .images import inspect, metrics, open_image, prepare
from .quality import review_mode
from .typography import color, place_text
from .workspace import field, require


def valid_pages(pages, expected, where):
    require(isinstance(pages, list) and bool(pages)
            and all(type(page) is int and 1 <= page <= expected for page in pages),
            "pagination.range", where, pages, f"physical page numbers from 1 to {expected}")
    require(len(pages) == len(set(pages)), "pagination.duplicate", where, pages, "unique pages")
    require(pages == sorted(pages), "pagination.order", where, pages, "increasing physical order")


def plan(sources, profile, layout_path, content_path, *, quality=None):
    layout = sources.json(layout_path)
    content = sources.json(content_path)
    geometry = profile.geometry
    for where, data in ((layout_path, layout), (content_path, content)):
        require(type(data.get("schema_version")) is int and data["schema_version"] == 1,
                "input.schema_version", where, data.get("schema_version"), 1, "BLOCKED")
    unit = field(layout, "unit", layout_path, str)
    require(bool(unit.strip()), "layout.unit", layout_path, unit, "explicit unit identifier")
    edition = field(layout, "edition_id", layout_path, str)
    require(bool(edition.strip()), "layout.edition", layout_path, edition, "explicit edition identifier")
    pages = field(layout, "pages", layout_path, list)
    valid_pages(pages, profile.pages, layout_path)
    require(len(pages) == 1 or len(pages) == 2 and pages[0] % 2 == 0 and pages[1] == pages[0] + 1,
            "pagination.facing", layout_path, pages, "a single page or consecutive even–odd facing pages")
    metadata = field(layout, "metadata", layout_path, dict)
    require(all(key in {"title", "author", "subject", "keywords"} and isinstance(value, str)
                for key, value in metadata.items()), "pdf.metadata", layout_path, metadata,
            "only explicitly provided title, author, subject and keywords strings")
    blocks = field(content, "blocks", content_path, dict)
    fonts = field(layout, "fonts", layout_path, dict)
    styles = field(layout, "styles", layout_path, dict)
    background = field(layout, "background", layout_path, dict)
    art = field(background, "path", layout_path, str)
    art_raw = sources.read(art)
    backgrounds, process = prepare(art_raw, art, geometry, len(pages), background.get("crop_px"),
                                   raster_ppi=quality["raster_ppi"] if review_mode(quality) else None)
    if quality is not None and not review_mode(quality):
        provenance = background.get("provenance")
        native = provenance.get("native_placed_ppi") if isinstance(provenance, dict) else None
        if native is not None:
            min_native = min(number(item, art) for item in native) if isinstance(native, list) and native else 0
            require(min_native + EPS >= profile.minimum_ppi, "image.native_ppi", art, native,
                    profile.minimum_ppi)
    process["input"] = inspect(art_raw, art, provenance=background.get("provenance"))
    plans = {page: dict(boxes=[], lines=[], vectors=[], images=[], checks=[]) for page in pages}
    for page, page_art in zip(pages, backgrounds):
        if not review_mode(quality):
            density(plans[page], profile, metrics(page_art, geometry.media), f"{art}:page {page}")
        plans[page]["background"] = page_art
    used = set()
    for i, element in enumerate(field(layout, "elements", layout_path, list)):
        where = f"{layout_path}:elements[{i}]"
        kind = field(element, "kind", where, str)
        require(kind in {"text", "label", "heading", "body", "bubble", "checkbox", "checklist",
                         "writing_line", "image"}, "layout.kind", where, kind, "supported element")
        page, box = locate(element, pages, profile, where)
        target = plans[page]
        target["boxes"].append(dict(kind=kind, rect=box, location=where))
        if kind in {"checkbox", "writing_line"}:
            vector(target, kind, box, element, profile, where)
        elif kind == "image":
            add_image(sources, target, element, box, profile, where)
        elif kind == "checklist":
            items = field(element, "items", where, list)
            require(items, "layout.checklist", where, items, "at least one checklist row")
            x0, y0, x1, y1 = box
            row = (y1 - y0) / len(items)
            size = number(element.get("checkbox_pt"), where, 1)
            gap = number(element.get("gap_pt"), where)
            stroke = number(element.get("stroke_pt"), where, profile.minimum_line)
            require(size + stroke < row and size + gap + stroke < x1 - x0, "layout.checklist",
                    where, [size, gap], [row, x1 - x0])
            for index, block in enumerate(items):
                top = y0 + index * row
                off = (row - size) / 2
                cb_x = x0 + stroke / 2
                vector(target, "checkbox", (cb_x, top + off, cb_x + size, top + off + size),
                       element, profile, where)
                add_text(target, blocks, used, block, element.get("style"), styles, fonts,
                         (cb_x + size + gap, top, x1, top + row), "label", profile, sources, where)
        else:
            add_text(target, blocks, used, element.get("block"), element.get("style"), styles, fonts,
                     box, kind, profile, sources, where)

    folios = field(layout, "folios", layout_path, dict)
    require(set(folios) == {str(page) for page in pages}, "layout.folios", layout_path,
            sorted(folios), [str(page) for page in pages], "BLOCKED")
    for page in pages:
        folio = folios[str(page)]
        where = f"{layout_path}:folios[{page}]"
        mode = field(folio, "mode", where, str)
        if mode == "omit":
            require(bool(field(folio, "reason", where, str).strip()), "layout.folio_exception", where,
                    folio["reason"], "an explicit numbering exception")
        else:
            require(mode == "badge", "layout.folio_mode", where, mode, "badge or omit")
            add_badge(plans[page], page, folio, profile, styles, fonts, sources, where)
    require(set(blocks) == used, "content.unplaced", content_path, sorted(set(blocks) - used),
            "all editorial blocks placed")
    return dict(pages=pages, plan=plans, art=art, art_process=process, metadata=metadata,
                unit=unit, edition=edition)


def locate(element, pages, profile, where):
    g = profile.geometry
    box = rectangle(element.get("box"), where)
    space = field(element, "space", where, str)
    if space == "spread":
        require(len(pages) == 2 and "page" not in element and not box[0] < g.width < box[2],
                "layout.gutter_crossing", where, box, "one side of the spread split")
        index = int(box[0] >= g.width)
        page = pages[index]
        box = box[0] - index * g.width, box[1], box[2] - index * g.width, box[3]
    else:
        require(space == "page", "layout.space", where, space, "page or spread")
        page = field(element, "page", where, int)
        require(page in pages, "pagination.range", where, page, pages)
    require(contains(g.safe(page), box), "layout.safe_area_and_gutter", where, box, g.safe(page))
    return page, box


def add_text(target, blocks, used, block, style, styles, fonts, box, role, profile, sources, where):
    require(isinstance(block, str) and block in blocks, "content.block", where, block,
            "a declared content block ID", "BLOCKED")
    used.add(block)
    target["lines"].extend(place_text(blocks[block], box, find_style(styles, style, where),
                                      role, profile, fonts, sources, where))


def find_style(styles, style, where):
    require(isinstance(style, str) and style in styles, "layout.style", where, style,
            "a declared text style ID", "BLOCKED")
    return styles[style]


def vector(target, kind, box, element, profile, where):
    stroke = number(element.get("stroke_pt"), where, profile.minimum_line)
    x0, y0, x1, y1 = box
    require(min(x1 - x0, y1 - y0) > stroke, "layout.stroke", where, stroke, "stroke inside element")
    if kind == "checkbox":
        half = stroke / 2
        box = x0 + half, y0 + half, x1 - half, y1 - half
    else:
        box = x0 + stroke / 2, (y0 + y1) / 2, x1 - stroke / 2, (y0 + y1) / 2
    target["vectors"].append(dict(kind=kind, rect=box, width=stroke, rgb=color(element.get("color"), where)))


def add_image(sources, target, element, box, profile, where):
    name = field(element, "path", where, str)
    raw = sources.read(name)
    details = inspect(raw, name, box, element.get("provenance"))
    image = open_image(raw, name)
    density(target, profile, details["effective_ppi"], where)
    if image.has_transparency_data:
        require(field(element, "flatten_to_background", where, bool), "image.alpha", where, True,
                "explicit flatten_to_background for transparent components")
    target["images"].append(dict(image=image, box=box, where=where, inspection=details,
                                 resample=element.get("allow_resample") is True))


def density(page, profile, ppi, where):
    require(min(ppi) + EPS >= profile.minimum_ppi, "kdp.effective_ppi", where, ppi, profile.minimum_ppi)
    if min(ppi) + EPS < profile.target_ppi:
        page["checks"].append(dict(rule="book.target_ppi", location=where, observed=ppi,
                                   expected=profile.target_ppi, status="WARNING"))
    if max(ppi) > profile.recommended_max_ppi + EPS:
        page["checks"].append(dict(rule="kdp.recommended_max_ppi", location=where, observed=ppi,
                                   expected=profile.recommended_max_ppi, status="WARNING"))


def add_badge(target, page, folio, profile, styles, fonts, sources, where):
    size = field(folio, "size_pt", where, list)
    offset = field(folio, "offset_from_safe_pt", where, list)
    require(len(size) == len(offset) == 2, "layout.badge_geometry", where, [size, offset],
            "width/height and outside/bottom offsets")
    width, height = [number(value, where, 1) for value in size]
    outside, bottom = [number(value, where) for value in offset]
    x0, _, x1, y1 = profile.geometry.safe(page)
    x = x1 - outside - width if page % 2 else x0 + outside
    y = y1 - bottom - height
    box = rectangle((x, y, x + width, y + height), where)
    require(contains(profile.geometry.safe(page), box), "layout.badge_safe", where, box,
            profile.geometry.safe(page))
    value = folio.get("label", str(page))
    require(isinstance(value, str) and (value == str(page) or
            isinstance(folio.get("reason"), str) and bool(folio["reason"].strip())),
            "layout.folio_label", where, value, "physical page numeral or a documented exception")
    add_image(sources, target, folio, box, profile, where)
    target["boxes"].append(dict(kind="badge", rect=box, location=where))
    style = find_style(styles, folio.get("style"), where)
    require(style.get("align") == "center", "layout.folio_align", where, style.get("align"), "center")
    numeral_box = folio.get("numeral_box_pt")
    nx0, ny0, nx1, ny1 = rectangle(numeral_box, where)
    require(contains((0, 0, width, height), (nx0, ny0, nx1, ny1)),
            "layout.folio_numeral", where, numeral_box, [0, 0, width, height])
    target["lines"].extend(place_text(value, (x + nx0, y + ny0, x + nx1, y + ny1),
                                      style, "folio", profile, fonts, sources, where))
