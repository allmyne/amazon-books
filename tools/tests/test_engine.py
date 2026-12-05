"""Assignment 05 acceptance tests using generated artwork and editorial text."""

from copy import deepcopy
from io import BytesIO
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageChops
import pymupdf as pdf
from reportlab.pdfgen.canvas import Canvas

from tools.book_engine.assembly import assemble, authorize, load_candidate
from tools.book_engine.configuration import load_profile, run_ruby, yaml
from tools.book_engine.images import inspect, prepare
from tools.book_engine import workspace
from tools.book_engine.layout import valid_pages
from tools.book_engine.preflight import inspect_pdf, open_pdf
from tools.book_engine.render import render_candidate
from tools.book_engine.workspace import EngineError, ROOT, Sources, digest, json_bytes, path, verify_workspace, write_output
from tools.tests.synthetic import fixture, relative, write_json

BOOK = "books/my_imaginary_space_travel_journal"
BOOK_ARGS = (f"{BOOK}/book_config.yaml", f"{BOOK}/book_bible/layout_rules.yaml",
             f"{BOOK}/book_bible/typography.yaml")


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        verify_workspace()
        parent = path("tmp", kind="dir")
        cls.temp = tempfile.TemporaryDirectory(prefix="book-engine-tests-", dir=parent)
        cls.addClassCleanup(cls.temp.cleanup)
        cls.directory = Path(cls.temp.name)
        cls.demo = cls.directory / "fixture"
        cls.config, cls.layout, cls.content = fixture(cls.demo)
        cls.prefix = relative(cls.demo)
        cls.profile = load_profile(Sources(), f"{cls.prefix}/book.json")
        cls.baseline = cls.render(cls.demo, "candidate", guides=True)

    @staticmethod
    def render(folder, name, **options):
        rel = relative(folder)
        return render_candidate(f"{rel}/book.json", f"{rel}/layout.json", f"{rel}/content.json",
                                f"{rel}/{name}", **options)

    def inputs(self, name, *, changes=None):
        config, layout, content = (deepcopy(self.config), deepcopy(self.layout), deepcopy(self.content))
        if changes:
            changes(config, layout, content)
        folder = self.directory / name
        folder.mkdir()
        for filename, record in (("book.json", config), ("layout.json", layout), ("content.json", content)):
            write_json(folder, filename, record)
        return folder

    def expect(self, rule, function, status=None):
        with self.assertRaises(EngineError) as context:
            function()
        self.assertEqual(context.exception.finding["rule"], rule)
        if status:
            self.assertEqual(context.exception.finding["status"], status)

    def baseline_pdf(self):
        return (self.demo / "candidate" / "candidate.pdf").read_bytes()

    def test_exact_book_geometry(self):
        profile = load_profile(Sources(), *BOOK_ARGS)
        self.assertEqual(profile.pages, 42)
        self.assertFalse(profile.confirmed_market)
        self.assertEqual(profile.geometry.media, (0, 0, 441, 666))
        self.assertEqual(profile.geometry.trim(4), (9, 9, 441, 657))
        self.assertEqual(profile.geometry.trim(5), (0, 9, 432, 657))

    def test_safe_area_measured_from_trim(self):
        geometry = load_profile(Sources(), *BOOK_ARGS).geometry
        self.assertEqual(geometry.safe(4), (45, 45, 405, 621))
        self.assertEqual(geometry.safe(5), (36, 45, 396, 621))
        self.assertEqual(geometry.gutter, (405, 477))
        for page in [4, 5]:
            x0, y0, x1, y1 = geometry.trim(page)
            self.assertEqual(geometry.safe(page), (x0 + 36, y0 + 36, x1 - 36, y1 - 36))

    def test_single_page_alternate_no_bleed(self):
        folder = self.directory / "alternate"
        fixture(folder, alternate=True, single=True)
        candidate = self.render(folder, "candidate")
        self.assertEqual(candidate["validation_status"], "PASS")
        raw = (folder / "candidate" / "candidate.pdf").read_bytes()
        with open_pdf(raw, "alternate") as document:
            self.assertEqual(len(document), 1)
            self.assertEqual(tuple(document[0].mediabox), (0, 0, 360, 576))
            self.assertEqual(tuple(document[0].trimbox), (0, 0, 360, 576))
            self.assertNotIn("badge", [box["kind"] for box in candidate["evidence"]["1"]["boxes"]])

    def test_pdf_left_and_right_export(self):
        self.assertEqual(self.baseline["validation_status"], "PASS")
        with open_pdf(self.baseline_pdf(), "synthetic") as document:
            self.assertEqual(len(document), 2)
            for index, page in enumerate(document):
                self.assertEqual(tuple(page.mediabox), (0, 0, 441, 666))
                self.assertEqual(tuple(page.trimbox), self.profile.geometry.trim(index + 2))
                self.assertEqual(tuple(page.bleedbox), (0, 0, 441, 666))

    def test_panorama_exact_pixel_reconstruction(self):
        raw = (self.demo / "art.png").read_bytes()
        images, evidence = prepare(raw, "synthetic art", self.profile.geometry, 2)
        self.assertEqual(evidence["slice_rects_px"], [(0, 0, 1838, 2775), (1838, 0, 3676, 2775)])
        self.assertFalse(evidence["resampling"])
        joined = Image.new("RGB", (3676, 2775))
        for i, image in enumerate(images):
            joined.paste(image, (i * 1838, 0))
        with Image.open(BytesIO(raw)) as original:
            self.assertIsNone(ImageChops.difference(original, joined).getbbox())

    def test_explicit_crop_and_no_implicit_stretch(self):
        with Image.open(self.demo / "art.png") as original:
            wider = Image.new("RGB", (original.width + 2, original.height))
            wider.paste(original, (1, 0))
        raw = BytesIO()
        wider.save(raw, "PNG")
        self.expect("image.aspect_ratio", lambda: prepare(raw.getvalue(), "wider",
                                                          self.profile.geometry, 2))
        _, info = prepare(raw.getvalue(), "wider", self.profile.geometry, 2, [1, 0, 3677, 2775])
        self.assertEqual(info["crop"], (1, 0, 3677, 2775))

    def test_gutter_and_unsafe_layout_rejected(self):
        for name, box, rule in [
            ("cross-center", [400, 125, 480, 160], "layout.gutter_crossing"),
            ("inner-clearance", [409, 125, 435, 160], "layout.safe_area_and_gutter"),
            ("outer-clearance", [35, 125, 60, 160], "layout.safe_area_and_gutter"),
        ]:
            with self.subTest(name=name):
                folder = self.inputs(name, changes=lambda c, layout, t: layout["elements"][4].update(box=box))
                self.expect(rule, lambda: self.render(folder, "out"))

    def test_text_wrap_and_vector_controls(self):
        spans = self.baseline["evidence"]["2"]["lines"]
        wraps = [line["text"] for line in spans if line["size"] == 14 and line["box"][1] == 140]
        self.assertGreater(len(wraps), 1)
        self.assertEqual(" ".join(wraps), self.content["blocks"]["editable"])
        with open_pdf(self.baseline_pdf(), "synthetic") as document:
            self.assertIn("The blue line", document[0].get_text())
            self.assertEqual(len(document[0].get_drawings()), 3)
            self.assertNotIn("PREVIEW", document[0].get_text())

    def test_horizontal_overflow(self):
        folder = self.inputs("wide-copy", changes=lambda c, l, text: text["blocks"].update(editable="W" * 40))
        self.expect("text.overflow.horizontal", lambda: self.render(folder, "out"))

    def test_vertical_overflow(self):
        folder = self.inputs("tall-copy", changes=lambda c, layout, t: layout["elements"][1].update(
            box=[65, 140, 180, 161]))
        self.expect("text.overflow.vertical", lambda: self.render(folder, "out"))

    def test_missing_font_style(self):
        folder = self.inputs("missing-font", changes=lambda c, layout, t: layout["fonts"].clear())
        self.expect("font.available", lambda: self.render(folder, "out"), "BLOCKED")

    def test_missing_font_file(self):
        def change(config, layout, content):
            layout["fonts"]["Vera/regular"]["path"] = f"{self.prefix}/missing.ttf"
        folder = self.inputs("missing-face", changes=change)
        self.expect("input.exists", lambda: self.render(folder, "out"), "BLOCKED")

    def test_unsupported_glyph_is_reported(self):
        folder = self.inputs("glyph", changes=lambda c, l, text: text["blocks"].update(editable="Try 字"))
        self.expect("font.glyphs", lambda: self.render(folder, "out"))

    def test_embedded_font_in_pdf(self):
        with open_pdf(self.baseline_pdf(), "synthetic") as document:
            for page in document:
                fonts = [xref for xref, _, _, name, *_ in page.get_fonts() if "Vera" in name]
                self.assertEqual(len(fonts), 1)
                self.assertTrue(document.extract_font(fonts[0])[3])
                self.assertEqual(len(page.get_fonts()), 1)

    def test_unembedded_font_in_external_pdf(self):
        output = BytesIO()
        canvas = Canvas(output, pagesize=(441, 666))
        canvas.drawString(70, 530, "Synthetic base font")
        canvas.showPage()
        canvas.save()
        findings = inspect_pdf(output.getvalue(), "synthetic", self.profile, [2]).findings
        self.assertIn(("font.pdf_embedding", "FAIL"), [(item["rule"], item["status"]) for item in findings])

    def test_source_resolution_and_embedded_image_resolution(self):
        art = (self.demo / "art.png").read_bytes()
        result = inspect(art, "synthetic", (0, 0, 882, 666), {"creator": "fixture"})
        self.assertEqual(result["mode"], "RGB")
        self.assertFalse(result["transparency"])
        self.assertAlmostEqual(result["effective_ppi"][0], 300.08163265)
        self.assertEqual(result["effective_ppi"][1], 300)
        self.assertEqual(result["provenance"]["creator"], "fixture")
        with open_pdf(self.baseline_pdf(), "synthetic") as document:
            self.assertEqual(document[0].get_image_info()[0]["width"], 1838)

    def test_low_resolution_background_rejected(self):
        folder = self.inputs("low-res")
        Image.new("RGB", (882, 666), "white").save(folder / "low.png")
        spec = Sources().json(f"{relative(folder)}/layout.json")
        spec["background"]["path"] = f"{relative(folder)}/low.png"
        write_json(folder, "layout.json", spec)
        self.expect("kdp.effective_ppi", lambda: self.render(folder, "out"))

    def test_page_number_badges_are_mirrored_and_live(self):
        with open_pdf(self.baseline_pdf(), "synthetic") as document:
            for index, page_number in enumerate((2, 3)):
                badge = next(box for box in self.baseline["evidence"][str(page_number)]["boxes"]
                             if box["kind"] == "badge")
                if page_number % 2:
                    self.assertAlmostEqual(badge["rect"][2], 396 - 5)
                else:
                    self.assertAlmostEqual(badge["rect"][0], 45 + 5)
                self.assertAlmostEqual(badge["rect"][3], 621 - 5)
                self.assertIn(str(page_number), document[index].get_text().splitlines())
                self.assertFalse(any(mask for _, mask, *_ in document[index].get_images()))

    def test_missing_art_blocked(self):
        folder = self.inputs("missing-art", changes=lambda c, layout, t: layout["background"].update(
            path=f"{self.prefix}/missing.png"))
        self.expect("input.exists", lambda: self.render(folder, "out"), "BLOCKED")

    def test_missing_content_block_is_blocked(self):
        folder = self.inputs("missing-block", changes=lambda c, l, t: t["blocks"].pop("editable"))
        self.expect("content.block", lambda: self.render(folder, "out"), "BLOCKED")

    def test_missing_and_conflicting_config(self):
        folder = self.inputs("bad-geometry", changes=lambda c, l, t: c.update(single_pdf_page_in=[6, 9]))
        self.expect("geometry.conflict", lambda: self.render(folder, "out"))
        missing = self.inputs("missing-geometry", changes=lambda c, l, t: c.pop("trim_in"))
        self.expect("input.trim_in", lambda: self.render(missing, "out"), "BLOCKED")

    def test_unsupported_market_and_printing(self):
        for key, value, rule in [("marketplace", "kdp_amazon_co_jp", "kdp.marketplace"),
                                 ("ink_paper", "unknown", "kdp.ink_paper")]:
            with self.subTest(key=key):
                folder = self.inputs(key, changes=lambda c, l, t: c.update({key: value}))
                self.expect(rule, lambda: self.render(folder, "out"), "BLOCKED")

    def test_yaml_rejects_duplicate_keys_and_object_tags(self):
        for index, content in enumerate(("trim: 6\ntrim: 7\n", "foo: !ruby/object:Object {}\n")):
            name = self.directory / f"unsafe-{index}.yaml"
            name.write_text(content)
            self.expect("input.yaml", lambda: yaml(Sources(), relative(name)))

    def test_wrong_dimensions_and_missing_pdf_page(self):
        with pdf.open() as document:
            document.new_page(width=400, height=600)
            result = inspect_pdf(document.tobytes(), "wrong", self.profile, [2, 3]).result()
        self.assertEqual(result["status"], "BLOCKED")  # PDF-only completeness is unresolved.
        failures = {item["rule"] for item in result["findings"] if item["status"] == "FAIL"}
        self.assertTrue({"geometry.media_box", "pagination.pdf_count"} <= failures)

    def test_encrypted_pdf_rejected(self):
        with open_pdf(self.baseline_pdf(), "fixture") as document:
            raw = document.tobytes(encryption=pdf.PDF_ENCRYPT_AES_256, owner_pw="owner-fixture",
                                   user_pw="reader-fixture")
        self.assertEqual(inspect_pdf(raw, "encrypted", self.profile, [2, 3]).result()["status"], "FAIL")

    def test_wrong_order_and_out_of_range(self):
        self.expect("pagination.order", lambda: valid_pages([3, 2], 24, "fixture"))
        self.expect("pagination.range", lambda: valid_pages([2, 25], 24, "fixture"))

    def test_preview_assembly_and_publishing_missing_pages(self):
        assembly = f"{self.prefix}/assembly.json"
        result = assemble(assembly, f"{self.prefix}/preview.pdf", preview=True)
        self.assertEqual(result["pages"], [2, 3])
        self.assertEqual(result["missing_pages"], [1, *range(4, 25)])
        with open_pdf((self.demo / "preview.pdf").read_bytes(), "preview") as doc:
            self.assertEqual(len(doc), 2)
            self.assertIn("PREVIEW - physical page 2", doc[0].get_text())
        self.expect("assembly.missing", lambda: assemble(assembly, f"{self.prefix}/publish.pdf",
                                                        preview=False), "BLOCKED")
        self.assertFalse((self.demo / "publish.pdf").exists())

    def test_duplicate_candidate_pages_rejected(self):
        assembly = Sources().json(f"{self.prefix}/assembly.json")
        assembly["candidates"] *= 2
        write_json(self.demo, "duplicate.json", assembly)
        self.expect("pagination.duplicate", lambda: assemble(f"{self.prefix}/duplicate.json",
                                                            f"{self.prefix}/duplicate.pdf", preview=True))

    def test_complete_unapproved_assembly_is_rejected(self):
        folder = self.directory / "full-unapproved"
        fixture(folder, alternate=True, single=True)
        prefix = relative(folder)
        layout = Sources().json(f"{prefix}/layout.json")
        candidates = []
        # All 24 output pages are physically present. Each unit deliberately
        # has no approval or review record, so authorization must reject it.
        for physical in range(1, 25):
            layout.update(pages=[physical], unit=f"test-page-{physical}")
            for element in layout["elements"]:
                element["page"] = physical
            layout["folios"] = {str(physical): {"mode": "omit", "reason": "Synthetic assembly fixture"}}
            write_json(folder, f"layout-{physical}.json", layout)
            result = render_candidate(f"{prefix}/book.json", f"{prefix}/layout-{physical}.json",
                                      f"{prefix}/content.json", f"{prefix}/page-{physical}", dpi=36)
            self.assertEqual(result["validation_status"], "PASS")
            candidates.append({"directory": f"{prefix}/page-{physical}"})
        write_json(folder, "full.json", dict(schema_version=1, config=f"{prefix}/book.json",
                                             edition_id="test-no-bleed", candidates=candidates))
        self.expect("input.review", lambda: assemble(f"{prefix}/full.json",
                                                     f"{prefix}/publish.pdf", preview=False), "BLOCKED")
        self.assertFalse((folder / "publish.pdf").exists())

    def test_publish_rechecks_pdf_even_when_bundle_digests_match(self):
        target = self.directory / "invalid-pdf-candidate"
        target.mkdir()
        original = self.demo / "candidate"
        for item in original.iterdir():
            (target / item.name).write_bytes(item.read_bytes())
        with open_pdf(self.baseline_pdf(), "altered fixture") as document:
            document[0].set_mediabox(pdf.Rect(0, 0, 440, 666))
            raw = document.tobytes()
        (target / "candidate.pdf").write_bytes(raw)
        manifest = deepcopy(self.baseline)
        manifest.pop("candidate_id")
        manifest["pdf_sha256"] = manifest["artifacts"]["candidate.pdf"] = digest(raw)
        manifest["candidate_id"] = digest(json_bytes(manifest))
        write_json(target, "manifest.json", manifest)
        bundle = relative(target)
        load_candidate(Sources(), bundle, verify_sources=True)
        write_json(target, "assembly.json", dict(schema_version=1, config=f"{self.prefix}/book.json",
                                                 edition_id="test-full-bleed", candidates=[dict(directory=bundle)]))
        destination = f"{bundle}/must-not-exist.pdf"
        self.expect("assembly.pdf_validation", lambda: assemble(f"{bundle}/assembly.json", destination,
                                                               preview=False))
        self.assertFalse((ROOT / destination).exists())

        raw = self.baseline_pdf()
        (target / "candidate.pdf").write_bytes(raw)
        manifest.pop("candidate_id")
        manifest["pdf_sha256"] = manifest["artifacts"]["candidate.pdf"] = digest(raw)
        manifest["validation_status"] = "WARNING"
        manifest["candidate_id"] = digest(json_bytes(manifest))
        write_json(target, "manifest.json", manifest)
        self.expect("assembly.stale_preflight", lambda: assemble(f"{bundle}/assembly.json", destination,
                                                                preview=False), "BLOCKED")
        self.assertFalse((ROOT / destination).exists())

    def test_approval_record_mismatch_dates_and_warning_gates(self):
        tags = {key: self.baseline[key] for key in ("candidate_id", "pdf_sha256", "pages")}
        review = dict(**tags, status="PASS", independent=True, name="Fixture reviewer", date="2026-12-05")
        approval = dict(**tags, status="APPROVED", name="Fixture owner", date="2026-12-05",
                        review_record_sha256=digest(json_bytes(review)))
        for updates, rule in [
            ({"pdf_sha256": "wrong"}, "assembly.approval_identity"),
            ({"pages": [2]}, "assembly.approval_identity"),
            ({"review_record_sha256": "wrong"}, "assembly.review_record_digest"),
            ({"date": "unknown"}, "assembly.approval_date"),
            ({"date": "2026-12-04"}, "assembly.approval_date"),
            ({"name": review["name"]}, "assembly.approval"),
        ]:
            with self.subTest(updates=updates):
                self.expect(rule, lambda: authorize(self.baseline, review, {**approval, **updates}, "fixture"),
                            "BLOCKED")
        self.expect("assembly.warnings", lambda: authorize({**self.baseline, "validation_status": "WARNING"},
                                                          review, approval, "fixture"), "BLOCKED")

    def test_probe_uses_same_restricted_ruby_environment_as_yaml(self):
        search = os.pathsep.join([".", str(ROOT / "tools"), os.environ.get("PATH", os.defpath)])
        with (patch.dict(os.environ, {"PATH": search, "RUBYOPT": "-rshould-not-load"}),
              patch("tools.book_engine.configuration.subprocess.run", wraps=subprocess.run) as launch):
            result = run_ruby("-e", "print 42", check=True, text=True)
        self.assertEqual(result.stdout, "42")
        _, options = launch.call_args
        self.assertEqual(set(options["env"]), {"PATH"})
        self.assertNotIn(".", options["env"]["PATH"].split(os.pathsep))
        self.assertNotIn(str(ROOT / "tools"), options["env"]["PATH"].split(os.pathsep))
        self.assertEqual(options["cwd"], ROOT)
        self.assertFalse(options.get("shell", False))

    def test_postscript_art_is_rejected_without_using_a_delegate(self):
        eps = b"%!PS-Adobe-3.0 EPSF-3.0\n%%BoundingBox: 0 0 1 1\n%%EndComments\n"
        with patch("PIL.EpsImagePlugin.Ghostscript", side_effect=AssertionError("delegate was called")):
            self.expect("image.readability", lambda: inspect(eps, "fixture.eps"))

    def test_workspace_rejects_replaced_links_and_preserves_existing_bytes(self):
        source = self.directory / "race-input"
        source.write_bytes(b"synthetic asset")
        forbidden = self.directory / "other-file"
        forbidden.write_bytes(b"other synthetic asset")
        original = workspace.check_entry

        def change_path(entry, kind, name):
            original(entry, kind, name)
            if name == relative(source):
                source.unlink()
                source.symlink_to(forbidden)

        with patch.object(workspace, "check_entry", side_effect=change_path):
            self.expect("workspace.symlink", lambda: Sources().read(relative(source)))
        self.expect("workspace.output", lambda: write_output(relative(forbidden), b"must not replace"))
        self.assertEqual(forbidden.read_bytes(), b"other synthetic asset")

        target = self.directory / "race-output"
        def occupy_destination(entry, kind, name):
            original(entry, kind, name)
            if name == relative(target):
                target.symlink_to(forbidden)

        with patch.object(workspace, "check_entry", side_effect=occupy_destination):
            with self.assertRaises(FileExistsError):
                write_output(relative(target), b"must not write through")
        self.assertEqual(forbidden.read_bytes(), b"other synthetic asset")

    def test_candidate_checksums_and_tamper_detection(self):
        manifest, raw = load_candidate(Sources(), f"{self.prefix}/candidate", verify_sources=True)
        self.assertEqual(digest(raw), manifest["pdf_sha256"])
        target = self.directory / "tampered"
        target.mkdir()
        for item in (self.demo / "candidate").iterdir():
            (target / item.name).write_bytes(item.read_bytes())
        (target / "spread.png").write_bytes(b"synthetic tamper")
        self.expect("candidate.artifact_digest", lambda: load_candidate(Sources(), relative(target)))

    def test_hybrid_single_block_change_and_stale_review(self):
        configuration = self.inputs("hybrid", changes=lambda c, l, t: t["blocks"].update(
            editable="The red line crosses the fold."))
        old = self.baseline
        before = digest((self.demo / "art.png").read_bytes())
        changed = self.render(configuration, "changed", guides=True)
        self.assertEqual(changed["validation_status"], "PASS")
        self.assertEqual(before, digest((self.demo / "art.png").read_bytes()))
        self.assertEqual(old["illustration"]["input"]["sha256"], changed["illustration"]["input"]["sha256"])
        self.assertNotEqual(old["pdf_sha256"], changed["pdf_sha256"])
        self.assertNotEqual(old["candidate_id"], changed["candidate_id"])
        self.assertEqual(old["layout_sha256"], changed["layout_sha256"])
        self.assertEqual(old["artifacts"]["page-003.png"], changed["artifacts"]["page-003.png"])
        images = []
        for folder in (self.demo / "candidate", configuration / "changed"):
            with Image.open(folder / "page-002.png") as image:
                images.append(image.convert("RGB"))
        delta = ImageChops.difference(*images).getbbox()
        self.assertIsNotNone(delta)
        scale = old["preview_settings"]["dpi"] / 72
        x0, y0, x1, y1 = [round(value * scale) for value in (65, 140, 180, 202)]
        self.assertTrue(x0 <= delta[0] < delta[2] <= x1 and y0 <= delta[1] < delta[3] <= y1, delta)
        with open_pdf((configuration / "changed" / "candidate.pdf").read_bytes(), "hybrid") as doc:
            self.assertIn("The red line", doc[0].get_text())
            self.assertNotIn("The blue line", doc[0].get_text())
        # In-memory assertions use dummy records only. No real review or
        # approval artifact is created and there is no publication.
        tags = {key: old[key] for key in ("candidate_id", "pdf_sha256", "pages")}
        review = dict(**tags, status="PASS", independent=True, name="Test reviewer fixture", date="2026-12-05")
        approval = dict(**tags, status="APPROVED", name="Test owner fixture", date="2026-12-05",
                        review_record_sha256=digest(json_bytes(review)))
        authorize(old, review, approval, "test only")
        self.expect("assembly.review_identity", lambda: authorize(changed, review, approval, "test only"),
                    "BLOCKED")

    def test_source_change_invalidates_manifest(self):
        folder = self.inputs("stale-source")
        self.render(folder, "candidate")
        write_json(folder, "content.json", dict(schema_version=1, blocks={}))
        self.expect("candidate.source_digest", lambda: load_candidate(Sources(), relative(folder / "candidate"),
                                                                     verify_sources=True), "BLOCKED")

    def test_review_guides_are_separate_from_pdf(self):
        folder = self.directory / "without-guides"
        folder.mkdir()
        could_render = render_candidate(f"{self.prefix}/book.json", f"{self.prefix}/layout.json",
                                        f"{self.prefix}/content.json", f"{relative(folder)}/candidate")
        self.assertEqual(could_render["pdf_sha256"], self.baseline["pdf_sha256"])
        self.assertIn("spread-guides.png", self.baseline["artifacts"])
        self.assertNotIn("spread-guides.png", could_render["artifacts"])

    def test_path_escape_links_and_overwrite_rejected(self):
        self.expect("workspace.path", lambda: path("../unrelated"))
        self.expect("workspace.path", lambda: path(str(ROOT / "README.md")))
        self.expect("workspace.path", lambda: path(".git/config"))
        self.expect("workspace.path", lambda: path(".GIT/config"))
        link = self.directory / "symbolic-input"
        link.symlink_to("/")
        self.expect("workspace.symlink", lambda: path(f"{relative(link)}/never-read"))
        self.expect("workspace.output", lambda: self.render(self.demo, "candidate"))


if __name__ == "__main__":
    unittest.main()
