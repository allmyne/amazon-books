"""Measure the actual PDF and keep technical findings distinct from review."""

from collections import Counter

import pymupdf as pdf

from .geometry import EPS, PT, contains, equal
from .workspace import EngineError, digest
from .quality import review_mode


class Report:
    def __init__(self):
        self.findings = []
        self.pending_market = False
        self.quality = None

    def add(self, rule, location, observed, expected, status="PASS"):
        self.findings.append(dict(rule=rule, location=location, observed=observed,
                                  expected=expected, status=status))

    def check(self, condition, rule, location, observed, expected):
        self.add(rule, location, observed, expected, "PASS" if condition else "FAIL")

    def result(self):
        counts = Counter(item["status"] for item in self.findings)
        status = next((name for name in ("BLOCKED", "FAIL", "WARNING") if counts[name]), "PASS")
        result = dict(status=status, counts=dict(counts), measurement_precision_pt=EPS,
                      measurement_precision_ppi=EPS, findings=self.findings, additional_evidence=[
                        dict(status="BLOCKED", evidence="visual", checks="art baked into raster, bleed intent, seams, legibility, print marks and overlap"),
                        dict(status="BLOCKED", evidence="independent", checks="exact-render review, rights and separate owner approval"),
                        dict(status="BLOCKED", evidence="unsupported", checks="full PDF/X conformance and KDP upload or proof acceptance"),
                    ])
        if self.quality is not None:
            result["production_quality"] = self.quality
        if self.pending_market:
            result["additional_evidence"].append(dict(
                status="BLOCKED", evidence="edition", checks="owner confirmation of marketplace and print settings"))
        return result

    def text(self):
        result = self.result()
        counts = ", ".join(f"{key} {value}" for key, value in sorted(result["counts"].items()))
        lines = [f"Automated preflight {result['status']} ({counts})"]
        if self.quality is not None:
            lines.append(f"Production quality: {self.quality['mode']}")
        for item in self.findings:
            if item["status"] != "PASS":
                lines.append(f"{item['status']} {item['rule']} at {item['location']}: "
                             f"observed {item['observed']!r}; expected {item['expected']!r}")
        for item in result["additional_evidence"]:
            lines.append(f"{item['status']} {item['evidence']} evidence: {item['checks']}")
        return "\n".join(lines) + "\n"


def open_pdf(data, location):
    try:
        doc = pdf.open(stream=data, filetype="pdf")
    except (ValueError, RuntimeError) as error:
        raise EngineError("pdf.readability", location, str(error), "readable PDF") from error
    if not doc.is_pdf or doc.is_encrypted or doc.needs_pass or doc.is_repaired or doc.metadata.get("encryption"):
        doc.close()
        raise EngineError("pdf.readability", location, "encrypted, repaired or wrong format",
                          "readable original unencrypted PDF")
    return doc


def inspect_pdf(data, location, profile, pages, plan=None, *, quality=None):
    report = Report()
    report.pending_market = not profile.confirmed_market
    report.quality = quality
    try:
        doc = open_pdf(data, location)
    except EngineError as error:
        report.findings.append(error.finding)
        return report
    geometry = profile.geometry
    with doc:
        report.add("pdf.readability", location, "readable, unrepaired and unencrypted", "readable, unrepaired and unencrypted")
        report.check(len(doc) == len(pages), "pagination.pdf_count", location, len(doc), len(pages))
        report.check(not doc.get_toc(), "pdf.bookmarks", location, len(doc.get_toc()), 0)
        if quality is not None:
            marker = (doc.metadata.get("subject") or "").split(" | ", 1)[0]
            expected_marker = quality["mode"].upper()
            report.check(marker == expected_marker, "quality.pdf_marker", location, marker, expected_marker)
        if plan is None:
            report.add("input.production_complete", location, "PDF only",
                       "candidate manifest and editable input evidence", "BLOCKED")
        for page, physical in zip(doc, pages):
            where = f"{location}:page {physical}"
            report.check(equal(tuple(page.mediabox), geometry.media), "geometry.media_box", where,
                         tuple(page.mediabox), geometry.media)
            report.check(page.rotation == 0 and equal(tuple(page.cropbox), geometry.media), "geometry.crop_rotation",
                         where, [tuple(page.cropbox), page.rotation], [geometry.media, 0])
            report.check(equal(tuple(page.trimbox), geometry.trim(physical)), "geometry.trim_box", where,
                         tuple(page.trimbox), geometry.trim(physical))
            report.check(equal(tuple(page.bleedbox), geometry.media), "geometry.bleed_box", where,
                         tuple(page.bleedbox), geometry.media)
            annotated = bool(page.first_annot or page.first_widget or page.first_link)
            report.check(not annotated, "pdf.annotations", where, annotated, False)
            images = page.get_image_info(xrefs=True)
            cover = any(equal(item["bbox"], geometry.media) for item in images)
            report.check(cover, "image.full_canvas_coverage", where, cover, True)
            for item in images:
                ix, iy = item["transform"][:2], item["transform"][2:4]
                width, height = pdf.Point(ix).norm(), pdf.Point(iy).norm()
                density = [item["width"] * PT / width if width else 0,
                           item["height"] * PT / height if height else 0]
                item_location = f"{where}:image object {item['xref']}"
                if review_mode(quality):
                    target = quality["raster_ppi"]
                    report.add("review.effective_ppi", item_location, density, target,
                               "PASS" if min(density) >= target * 0.9 else "WARNING")
                else:
                    report.check(min(density) + EPS >= profile.minimum_ppi, "kdp.effective_ppi",
                                 item_location, density, profile.minimum_ppi)
                attached = item["xref"] > 0 or bool(item.get("size"))
                report.check(attached, "pdf.embedded_image", item_location, attached, True)
            transparency = any(mask for _, mask, *_ in page.get_images(full=True))
            drawings = page.get_drawings()
            traces = page.get_texttrace()
            transparency |= any((item.get(key) or 0) not in (0, 1)
                                for item in drawings for key in ("fill_opacity", "stroke_opacity"))
            transparency |= any(t["opacity"] != 1 for t in traces)
            report.check(not transparency, "pdf.detected_transparency", where, transparency, False)

            for trace in traces:
                report.check(trace["type"] != 3 and trace["opacity"] > 0, "pdf.visible_text", where,
                             [trace["type"], trace["opacity"]], "visible text")
            for word in page.get_text("words", flags=pdf.TEXTFLAGS_WORDS & ~pdf.TEXT_MEDIABOX_CLIP):
                bound = word[:4]
                report.check(contains(geometry.safe(physical), bound), "text.safe_area_and_gutter",
                             where, [word[4], bound], geometry.safe(physical))
            for trace in traces:
                report.check(trace["size"] + EPS >= profile.minimum_font, "text.minimum_size", where,
                             trace["size"], profile.minimum_font)
                bad = [glyph[0] for glyph in trace["chars"] if glyph[0] == 65533 or glyph[1] == 0]
                report.check(not bad, "font.pdf_glyphs", where, bad, [])
            used = {span["font"].split("+")[-1] for span in traces}
            resources = {name.split("+")[-1]: xref for xref, _, _, name, *_ in page.get_fonts()}
            for name in sorted(used):
                xref = resources.get(name, 0)
                embedded = bool(xref and doc.extract_font(xref)[3])
                report.check(embedded, "font.pdf_embedding", where, [name, embedded], "embedded font")
            if plan is not None:
                check_plan(report, page, physical, where, plan[physical], geometry, images, drawings)
    return report


def check_plan(report, page, physical, where, plan, geometry, images, drawings):
    report.findings.extend(plan.get("checks", []))
    report.add("input.production_complete", where, "source snapshot validated", "complete source snapshot")
    expected_raster = plan["composed_raster_sha256"]
    raster = None
    if len(images) == 1 and images[0]["xref"] > 0 and equal(images[0]["bbox"], geometry.media):
        xref = images[0]["xref"]
        if review_mode(report.quality):
            expected_raster = plan.get("embedded_jpeg_sha256")
            embedded = page.parent.extract_image(xref)
            if embedded and embedded["ext"] == "jpeg":
                raster = digest(embedded["image"])
        else:
            pixmap = pdf.Pixmap(page.parent, xref)
            raster = digest(pixmap.samples)
    report.check(raster is not None and raster == expected_raster, "image.composed_raster_integrity",
                 where, raster, expected_raster)
    actual_controls = [dict(kind=draw["items"][0][0], rect=tuple(draw["rect"]),
                            rgb=draw["color"], width=draw["width"])
                       for draw in drawings if draw["type"] == "s" and len(draw["items"]) == 1]
    expected_controls = plan["vectors"]
    controls_match = len(drawings) == len(actual_controls) == len(expected_controls) and all(
        actual["kind"] == {"checkbox": "re", "writing_line": "l"}[expected["kind"]]
        and equal(actual["rect"], expected["rect"]) and equal(actual["rgb"], expected["rgb"])
        and abs(actual["width"] - expected["width"]) <= EPS
        for actual, expected in zip(actual_controls, expected_controls))
    report.check(controls_match, "layout.actual_vector_controls", where, actual_controls, expected_controls)
    actual_lines = [line for block in page.get_text("dict")["blocks"] if block["type"] == 0
                    for line in block["lines"]]
    actual_spans = [span for line in actual_lines for span in line["spans"]]
    remaining = list(actual_spans)
    for expected in plan["lines"]:
        match = next((span for span in remaining
                      if span["text"] == expected["text"] and
                      equal(span["origin"], (expected["x"], expected["baseline"])) and
                      abs(span["size"] - expected["size"]) <= EPS), None)
        report.check(match is not None, "text.actual_copy", where,
                     match["text"] if match else None, expected["text"])
        if match:
            remaining.remove(match)
            # PDF text bbox may include full font ascenders/descenders. Tight
            # word bounds plus those conservative line extents catch clipping risk.
            report.check(contains(expected["box"], match["bbox"]),
                         "text.box_and_clipping", where, match["bbox"], expected["box"])
    report.check(not remaining, "text.unexpected_spans", where, [s["text"] for s in remaining], [])
    for element in plan["boxes"]:
        report.check(contains(geometry.safe(physical), element["rect"]), "layout." + element["kind"],
                     element["location"], element["rect"], geometry.safe(physical))
