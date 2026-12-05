"""Regression coverage for the creative package and portable setup dashboard."""

import csv
from html.parser import HTMLParser
from io import BytesIO, StringIO
from pathlib import Path
import posixpath
import re
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

from PIL import Image

from tools.book_engine.dashboard import get_units, render_dashboard
from tools.book_engine.preflight import open_pdf
from tools.book_engine.render import render_candidate
from tools.book_engine.visual_review import ASSESSMENT, build
from tools.book_engine.workspace import EngineError, Sources, digest, path, write_output
from tools.tests.synthetic import fixture, relative, write_json

BOOK = "books/my_imaginary_space_travel_journal"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = []
        self.units = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "a":
            self.anchors.append(attributes["href"])
        if tag == "article":
            self.units.append(attributes["id"])


class SetupTests(unittest.TestCase):
    def test_dashboard_matches_all_live_setup_records_and_links(self):
        sources = Sources()
        _, pages, ordered = get_units(sources, BOOK)
        self.assertEqual(pages, list(range(1, 43)))
        self.assertEqual(len(ordered), 23)
        output = render_dashboard(BOOK)
        self.assertEqual(output, sources.read(f"{BOOK}/production-dashboard.html"))
        html = Links()
        html.feed(output.decode())
        self.assertEqual(html.units, [unit for unit, _ in ordered])
        for href in html.anchors:
            if href.startswith("#"):
                self.assertIn(href[1:], html.units)
            else:
                path(f"{BOOK}/{unquote(href)}")

        required = ("AGENTS.md", "requirements.md", "content.md", "illustration_prompt.md",
                    "references/README.md", "production-brief.md", "startup-prompt.txt")
        for unit, record in ordered:
            base = f"{BOOK}/spreads/{unit}"
            self.assertEqual(record["pages"], sources.json(f"{base}/layout.json")["pages"])
            for folder in ("approved", "reviews", "versions"):
                path(f"{base}/{folder}", kind="dir")
            for filename in required:
                document = sources.read(f"{base}/{filename}").decode()
                if filename.endswith(".md"):
                    for match in re.finditer(r"\]\(([^()]+)\)", document):
                        link = urlsplit(match.group(1))
                        if link.scheme or not link.path:
                            continue
                        location = posixpath.normpath(f"{base}/{posixpath.dirname(filename)}/{unquote(link.path)}")
                        path(location, kind="dir" if link.path.endswith("/") else "file")

    def test_creative_package_without_original_uses_exact_pdf(self):
        with tempfile.TemporaryDirectory(prefix="creative-review-", dir=path("tmp", kind="dir")) as temp:
            folder = path(f"{relative(Path(temp))}/fixture", kind="new")
            fixture(folder, alternate=True, single=True)
            prefix = relative(folder)
            candidate = render_candidate(f"{prefix}/book.json", f"{prefix}/layout.json",
                                         f"{prefix}/content.json", f"{prefix}/candidate")
            assessment = {key: "Synthetic evidence." for key in ASSESSMENT}
            assessment["candidate_id"] = candidate["candidate_id"]
            write_json(folder, "assessment.json", assessment)
            build(f"{prefix}/candidate", f"{prefix}/assessment.json", f"{prefix}/review")
            sources = Sources()
            for variant in ("clean", "technical"):
                with open_pdf(sources.read(f"{prefix}/review/{variant}-review.pdf"), variant) as doc:
                    self.assertEqual(len(doc), 2)
                    self.assertAlmostEqual(doc[0].get_image_info()[0]["transform"][0] /
                                           doc[0].get_image_info()[0]["transform"][3], 360 / 576, places=5)
                    self.assertEqual(bool(doc[0].get_drawings()), variant == "technical")
            assessment["candidate_id"] = "stale"
            write_json(folder, "wrong.json", assessment)
            with self.assertRaisesRegex(EngineError, "comparison.assessment_candidate"):
                build(f"{prefix}/candidate", f"{prefix}/wrong.json", f"{prefix}/wrong")

    def test_historical_package_preserves_originals_and_proportions(self):
        with tempfile.TemporaryDirectory(prefix="historical-review-", dir=path("tmp", kind="dir")) as temp:
            folder = path(f"{relative(Path(temp))}/fixture", kind="new")
            fixture(folder, alternate=True, single=True)
            prefix = relative(folder)
            candidate = render_candidate(f"{prefix}/book.json", f"{prefix}/layout.json", f"{prefix}/content.json",
                                         f"{prefix}/candidate", quality="detailed-review")
            name = f"{prefix}/square.png"
            buffer = BytesIO()
            Image.new("RGB", (240, 240), "#92a4bc").save(buffer, format="PNG")
            original = buffer.getvalue()
            write_output(name, original)
            table = StringIO()
            writer = csv.writer(table)
            writer.writerow(("repository_destination", "sha256"))
            writer.writerow((name, digest(original)))
            write_output(f"{prefix}/inventory.csv", table.getvalue().encode())
            write_json(folder, "mapping.json", {"unit": candidate["unit"], "inventory": f"{prefix}/inventory.csv",
                       "originals": {f"page-{candidate['pages'][0]:03}.png": {"path": name}}})
            assessment = {key: "Synthetic evidence." for key in ASSESSMENT}
            assessment["candidate_id"] = candidate["candidate_id"]
            write_json(folder, "assessment.json", assessment)
            build(f"{prefix}/candidate", f"{prefix}/assessment.json", f"{prefix}/review",
                  "detailed-review", f"{prefix}/mapping.json")
            sources = Sources()
            self.assertEqual(sources.read(name), original)
            index = sources.json(f"{prefix}/review/sizes.json")
            self.assertEqual(index["production_quality"]["raster_ppi"], 180)
            self.assertEqual(index["unregistered_historical_sheets"], list(
                sources.json(f"{prefix}/mapping.json")["originals"]))
            with open_pdf(sources.read(f"{prefix}/review/original-vs-regenerated-technical.pdf"), "comparison") as doc:
                original_info, candidate_info = doc[0].get_image_info()
                self.assertAlmostEqual(original_info["transform"][0] / original_info["transform"][3], 1)
                self.assertAlmostEqual(candidate_info["transform"][0] / candidate_info["transform"][3], 360 / 576)
