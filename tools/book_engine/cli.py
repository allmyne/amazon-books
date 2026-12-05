"""Command line entry points for the deterministic publishing pipeline."""

import argparse
from importlib import import_module
from importlib.metadata import PackageNotFoundError, version
import platform
import subprocess

from .workspace import EngineError, Sources, json_bytes, require, verify_workspace, write_output


def parser():
    command = argparse.ArgumentParser(prog="python3 -B -m tools.book_engine")
    modes = command.add_subparsers(dest="command", required=True)
    modes.add_parser("environment", help="check the offline toolchain")
    image = modes.add_parser("inspect-image", help="inspect a raster and its intended placement")
    image.add_argument("image")
    image.add_argument("--size-pt", nargs=2, type=float, metavar=("WIDTH", "HEIGHT"))
    image.add_argument("--provenance", help="project-relative JSON provenance record")
    for mode in ("geometry", "render", "validate"):
        sub = modes.add_parser(mode, help={
            "geometry": "derive print geometry from authoritative rules",
            "render": "render and preflight a new candidate bundle",
            "validate": "inspect an existing PDF or candidate bundle",
        }[mode])
        sub.add_argument("--config", required=True)
        sub.add_argument("--book-layout")
        sub.add_argument("--typography")
        if mode == "render":
            sub.add_argument("--layout", required=True)
            sub.add_argument("--content", required=True)
            sub.add_argument("--output", required=True)
            sub.add_argument("--guides", action="store_true")
            sub.add_argument("--dpi", type=int, help="override PDF preview DPI")
            sub.add_argument("--quality", choices=("draft", "detailed-review", "final-print"),
                             help="studio production quality (default: draft)")
        if mode == "validate":
            target = sub.add_mutually_exclusive_group(required=True)
            target.add_argument("--pdf")
            target.add_argument("--candidate")
            sub.add_argument("--pages", nargs="+", type=int)
            sub.add_argument("--report", help="new report directory for JSON and text")
    verify = modes.add_parser("verify-candidate", help="verify exact candidate and preview hashes")
    verify.add_argument("candidate")
    verify.add_argument("--verify-sources", action="store_true")
    handoff = modes.add_parser("prepare-handoff", help="bind a candidate to independent review inputs")
    handoff.add_argument("specification")
    handoff.add_argument("--output", required=True)
    check = modes.add_parser("verify-handoff", help="verify review inputs and replay PDF previews")
    check.add_argument("handoff")
    merge = modes.add_parser("assemble", help="assemble a preview or an independently approved interior")
    merge.add_argument("specification")
    merge.add_argument("--output", required=True)
    flag = merge.add_mutually_exclusive_group(required=True)
    flag.add_argument("--preview", action="store_true")
    flag.add_argument("--publish", action="store_true")
    return command


def environment():
    dependencies = {}
    for package, module in (("Pillow", "PIL.Image"), ("PyMuPDF", "pymupdf"), ("reportlab", "reportlab.pdfgen.canvas")):
        try:
            import_module(module)
            dependencies[package] = version(package)
        except (ImportError, OSError, PackageNotFoundError) as error:
            dependencies[package] = f"BLOCKED: {error}"
    try:
        from .configuration import run_ruby
        ruby = run_ruby("-rpsych", "-e", 'puts "#{RUBY_VERSION} / Psych #{Psych::VERSION}"',
                        check=True, text=True)
        dependencies["ruby"] = ruby.stdout.strip()
    except (OSError, subprocess.SubprocessError) as error:
        dependencies["ruby"] = f"BLOCKED: {error}"
    status = "BLOCKED" if any(item.startswith("BLOCKED:") for item in dependencies.values()) else "PASS"
    return dict(status=status, python=platform.python_version(), platform=platform.platform(),
                dependencies=dependencies)


def dispatch(args):
    command = args.command
    if command == "environment":
        return environment()
    if command == "inspect-image":
        from .geometry import rectangle
        from .images import inspect
        sources = Sources()
        where = args.image
        placement = rectangle([0, 0, *args.size_pt], where) if args.size_pt else None
        provenance = sources.json(args.provenance) if args.provenance else None
        return inspect(sources.read(where), where, placement, provenance)
    if command == "render":
        from .render import render_candidate
        manifest = render_candidate(args.config, args.layout, args.content, args.output,
                                    book_layout=args.book_layout, typography=args.typography,
                                    guides=args.guides, dpi=args.dpi, quality=args.quality)
        return dict(status=manifest["validation_status"], candidate_id=manifest["candidate_id"],
                    pdf_sha256=manifest["pdf_sha256"], output=args.output)
    if command in {"geometry", "validate"}:
        from .configuration import load_profile
        sources = Sources()
        profile = load_profile(sources, args.config, args.book_layout, args.typography)
        if command == "geometry":
            g = profile.geometry
            return dict(media_pt=g.media, even_trim_pt=g.trim(2), odd_trim_pt=g.trim(3),
                        even_safe_pt=g.safe(2), odd_safe_pt=g.safe(3), spread_gutter_pt=g.gutter,
                        expected_edition_pages=profile.pages, confirmed_market=profile.confirmed_market)
        return validate(args, sources, profile)
    if command == "verify-candidate":
        from .assembly import load_candidate
        manifest, _ = load_candidate(Sources(), args.candidate, verify_sources=args.verify_sources)
        return dict(status="PASS", candidate_id=manifest["candidate_id"], pdf_sha256=manifest["pdf_sha256"])
    if command == "prepare-handoff":
        from .handoff import create
        return create(args.specification, args.output)
    if command == "verify-handoff":
        from .handoff import verify_command
        return verify_command(args.handoff)
    from .assembly import assemble
    return assemble(args.specification, args.output, preview=args.preview)


def validate(args, sources, profile):
    from dataclasses import asdict
    from .assembly import load_candidate
    from .layout import valid_pages
    from .preflight import inspect_pdf
    from .quality import recorded_quality
    evidence = quality = None
    if args.candidate:
        require(args.pages is None, "validation.pages", args.candidate, args.pages, "manifest pages")
        manifest, raw = load_candidate(sources, args.candidate, verify_sources=True)
        quality = recorded_quality(sources, manifest, args.candidate)
        pages = manifest["pages"]
        require(json_bytes(manifest["profile"]) == json_bytes(asdict(profile)), "candidate.profile",
                args.candidate, manifest["profile"], asdict(profile), "BLOCKED")
        evidence = {int(page): data for page, data in manifest["evidence"].items()}
        location = f"{args.candidate}/candidate.pdf"
    else:
        location = args.pdf
        raw = sources.read(location)
        require(args.pages is not None, "validation.pages", location, args.pages,
                "explicit physical page indices", "BLOCKED")
        pages = args.pages
    valid_pages(pages, profile.pages, location)
    report = inspect_pdf(raw, location, profile, pages, evidence, quality=quality)
    result = report.result()
    if args.report:
        write_output(args.report, {"preflight.json": json_bytes(result), "preflight.txt": report.text().encode()})
    return result


def main():
    args = parser().parse_args()
    try:
        verify_workspace()
        result = dispatch(args)
    except EngineError as error:
        result = {"status": error.finding["status"], "findings": [error.finding]}
    except (OSError, RuntimeError, ImportError) as error:
        result = {"status": "BLOCKED", "findings": [
            dict(rule="execution", location=args.command, observed=str(error),
                 expected="available dependencies and accessible authorized inputs", status="BLOCKED")]}
    print(json_bytes(result).decode(), end="")
    return {"FAIL": 1, "BLOCKED": 2}.get(result.get("status"), 0)
