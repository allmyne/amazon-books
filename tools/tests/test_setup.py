"""Regression coverage for the creative package and portable setup dashboard."""

import base64
import csv
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
from io import BytesIO, StringIO
from pathlib import Path
import posixpath
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

from PIL import Image

from tools.book_engine.dashboard import anchor_for, check, get_units, render_dashboard
from tools.book_engine.dashboard_markdown import render_markdown
from tools.book_engine.preflight import open_pdf
from tools.book_engine.render import render_candidate
from tools.book_engine.visual_review import ASSESSMENT, build
from tools.book_engine.workspace import EngineError, Sources, digest, json_bytes, path, write_output
from tools.tests.synthetic import fixture, relative, write_json

BOOK = "books/my_imaginary_space_travel_journal"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = []
        self.units = []
        self.ids = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.append(attributes["id"])
        if tag == "img":
            self.images.append(attributes["src"])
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
        output = sources.read(check(BOOK))
        html = Links()
        html.feed(output.decode())
        self.assertEqual(html.units, [unit for unit, _ in ordered])
        self.assertEqual(len(html.ids), len(set(html.ids)))
        self.assertTrue(all(href.startswith("#") and href[1:] in html.ids for href in html.anchors))
        self.assertGreater(len(html.images), len(ordered))
        self.assertTrue(all(src.startswith("data:image/jpeg;base64,") for src in html.images))
        self.assertEqual(output.count(b"<summary>Production brief</summary>"), 23)
        self.assertEqual(output.count(b"<summary>Startup prompt"), 23)
        self.assertEqual(output.count(b"<summary>Illustration prompt</summary>"), 23)

        management = output.decode().split('id="studio-management"', 1)[1].split('<nav ', 1)[0]
        self.assertIn("Studio status, operating model and investigations", management)
        self.assertIn("Completed milestones, priorities and owner decisions", management)
        self.assertIn("Historical assignments and verification", management)
        self.assertIn("Copy management startup prompt", management)
        self.assertIn(escape(sources.read("management/startup-prompt.txt").decode().strip()), management)
        for request in path("management/requests", kind="dir").glob("*.md"):
            self.assertIn(f'id="{anchor_for(f"management/requests/{request.name}")}"', management)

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

    def test_dashboard_shows_incremental_art_and_keeps_proof_history_separate(self):
        sources = Sources()
        stamp = datetime(2026, 12, 5, 12, 34, 56, tzinfo=timezone.utc)
        html = render_dashboard(BOOK, stamp, sources=sources).decode()
        self.assertIn('datetime="2026-12-05T12:34:56+00:00"', html)
        self.assertEqual(html.count('<article id='), 23)
        expected = {"P08_P09": 8, "P10_P11": 2, "P12_P13": 3, "P14_P15": 1, "P16_P17": 2}
        for unit, pdfs in expected.items():
            card = html.split(f'<article id="{unit}">', 1)[1].split('</article>', 1)[0]
            self.assertIn(f'Historical PDF proofs ({pdfs})', card)
            self.assertIn('data:image/jpeg;base64,', card)
            self.assertIn('No exact artwork approval recorded', card)
        venus = html.split('<article id="P16_P17">', 1)[1].split('</article>', 1)[0]
        self.assertIn('Corrected page 16 illustration · awaiting artistic approval', venus)
        self.assertIn('Recovered illustrations (5)', venus)
        self.assertIn('<summary>Recovered editorial copy and creative feedback</summary>', venus)
        self.assertIn('Next stop: Venus!', venus)
        self.assertIn('Copy resume prompt', venus)
        self.assertNotIn('Open current draft PDF', venus)
        art = sources.json(f"{BOOK}/production_status.yaml")["units"]["P16_P17"]["latest_identifiable_illustration"]
        self.assertTrue(art.endswith('/a_vibrant_polished_highly_detailed_cartoon_educa.png'))
        match = re.search(
            rf'<details class="artwork" id="{anchor_for(art)}">\s*'
            r'<summary class="preview"><img src="data:image/jpeg;base64,([^"]+)', venus)
        self.assertIsNotNone(match)
        with Image.open(BytesIO(sources.read(f"{BOOK}/{art}"))) as source:
            expected_image = source.convert("RGB")
            expected_image.thumbnail((780, 640), Image.Resampling.LANCZOS)
        expected_jpeg = BytesIO()
        expected_image.save(expected_jpeg, format="JPEG", quality=82, optimize=True, subsampling=2)
        self.assertEqual(base64.b64decode(match[1], validate=True), expected_jpeg.getvalue())
        pilot = html.split('<article id="P04_P05">', 1)[1].split('</article>', 1)[0]
        draft = "spreads/P04_P05/versions/v03/creative-draft/candidate.pdf"
        self.assertIn(draft, pilot)
        self.assertIn(digest(sources.read(f"{BOOK}/{draft}")), pilot)
        for page in (4, 5):
            for variant in ("Clean", "Technical"):
                self.assertIn(f'alt="Page {page} · {variant} visual preview"', pilot)
        self.assertIn('Unapproved draft v03 preserved', pilot)
        self.assertIn('v01 · art-original.png', pilot)
        self.assertIn('v03 · page-5-edit-native.png', pilot)
        self.assertIn('Copy resume prompt', pilot)

    def test_dashboard_reflects_tracker_inventory_brief_and_prompt_changes(self):
        sources = Sources()
        tracker_path = f"{BOOK}/production_status.yaml"
        tracker = sources.json(tracker_path)
        row = tracker["units"]["P16_P17"]
        row["latest_identifiable_illustration"] = row["latest_identifiable_illustration"].replace(
            "a_vibrant_polished_highly_detailed_cartoon_educa.png",
            "a_vibrant_high_detail_cartoon_infographic_page_f.png")
        row["latest_illustration_label"] = "New artwork awaiting review"
        row["latest_revision"] = "v07"
        row["last_material_update"] = "2026-12-06"
        row["last_material_update_note"] = "Updated lighting and copy"
        row["current_editorial_text"] = "spreads/P16_P17/requirements.md"
        row["owner_feedback"] = "spreads/P16_P17/production-brief.md"
        row["artistically_approved_artwork"] = row["identifiable_historical_reference"]
        row["artistic_approval_evidence"] = row["source_notes"]
        row["outstanding_corrections"] = "Correct the featured character."
        row["creative_approval"] = "Creative review queued"
        sources.data[tracker_path] = json_bytes(tracker)
        unit = f"{BOOK}/spreads/P16_P17"
        brief = f"{unit}/production-brief.md"
        sources.data[brief] = sources.read(brief).replace(b"## Owner decisions\n\n",
                                                        b"## Owner decisions\n\nChoose a reference. ", 1)
        editorial = f"{BOOK}/{row['current_editorial_text']}"
        sources.data[editorial] = b"New draft copy: Venus rotates slowly."
        illustration = f"{unit}/illustration_prompt.md"
        sources.data[illustration] = b"New illustration instructions: preserve the cockpit framing."
        prompt = f"{unit}/startup-prompt.txt"
        sources.data[prompt] = sources.read(prompt) + b"Review the featured variant."
        inventory = f"{BOOK}/{tracker['incremental_recovery']['asset_inventory']}"
        entries = list(csv.DictReader(StringIO(sources.read(inventory).decode())))
        entries = [item for item in entries if item["filename"] != "Venus_16_Full_Bleed.pdf"]
        table = StringIO()
        writer = csv.DictWriter(table, fieldnames=entries[0].keys())
        writer.writeheader()
        writer.writerows(entries)
        sources.data[inventory] = table.getvalue().encode()
        html = render_dashboard(BOOK, datetime(2026, 12, 5, tzinfo=timezone.utc), sources=sources).decode()
        card = html.split('<article id="P16_P17">', 1)[1].split('</article>', 1)[0]
        for expected in ("New artwork awaiting review", "Correct the featured character.",
                         "Creative review queued", "Choose a reference.", "Review the featured variant.",
                         "Historical PDF proofs (1)", "Approved artwork", "Approval record",
                         "v07", "2026-12-06 · Updated lighting and copy", "Latest owner feedback",
                         "New draft copy: Venus rotates slowly.", "preserve the cockpit framing.",
                         "Revision and artwork history", "<summary>Illustration prompt</summary>",
                         'a_vibrant_high_detail_cartoon_infographic_page_f.png'):
            self.assertTrue(expected in card, expected)
        self.assertNotIn("Venus_16_Full_Bleed.pdf · page", card)
        featured = card.split('<div class="preview-list">', 1)[1].split('</div>', 1)[0]
        self.assertEqual(re.findall(r'<details class="artwork" id="([^"]+)', featured), [
            anchor_for(row["latest_identifiable_illustration"]),
            anchor_for(row["artistically_approved_artwork"]),
        ])
        with patch("tools.book_engine.dashboard.Sources", return_value=sources):
            with self.assertRaisesRegex(EngineError, "dashboard.stale"):
                check(BOOK)

    def test_dashboard_formats_records_and_escapes_supplied_markup(self):
        result = render_markdown("""# Brief

| Question | Decision |
| --- | --- |
| What changed? | **Lighting** |

- Current
  - Keep cockpit framing

<script>unsafe()</script>
[Brief](brief.md) [External](https://example.com)
""", lambda location: "#brief" if location == "brief.md" else None)
        for expected in ("<h3>Brief</h3>", "<table>", "<td><strong>Lighting</strong></td>",
                         "<li><p>Keep cockpit framing</p></li>", "&lt;script&gt;",
                         '<a href="#brief">Brief</a> External'):
            self.assertIn(expected, result)
        self.assertNotIn("<script>", result)
        self.assertNotIn("https://", result)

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
