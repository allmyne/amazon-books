"""Verify candidate identity and explicit review records before assembly."""

from dataclasses import asdict
from datetime import date

import pymupdf as pdf

from .configuration import load_profile
from .layout import valid_pages
from .preflight import inspect_pdf, open_pdf
from .quality import recorded_quality
from .workspace import Sources, digest, field, json_bytes, path, require, write_output


def load_manifest(sources, directory):
    path(directory, kind="dir")
    where = f"{directory}/manifest.json"
    manifest = sources.json(where)
    require(type(manifest.get("schema_version")) is int and manifest["schema_version"] == 1,
            "candidate.schema", where, manifest.get("schema_version"), 1, "BLOCKED")
    identifier = field(manifest, "candidate_id", where, str)
    payload = {key: value for key, value in manifest.items() if key != "candidate_id"}
    require(digest(json_bytes(payload)) == identifier, "candidate.manifest_digest", where, identifier,
            "SHA-256 of canonical manifest payload")
    artifacts = field(manifest, "artifacts", where, dict)
    require({"candidate.pdf", "preflight.json", "preflight.txt"} <= artifacts.keys(),
            "candidate.artifacts", where, list(artifacts), "PDF and both preflight reports")
    return manifest


def pdf_from_manifest(sources, directory, manifest):
    raw = sources.read(f"{directory}/candidate.pdf")
    observed = digest(raw)
    expected = manifest.get("pdf_sha256")
    require(observed == expected, "candidate.pdf_digest", f"{directory}/manifest.json", observed, expected)
    return raw


def load_candidate_pdf(sources, directory):
    """Read the exact PDF identified by a canonical manifest for visual replay."""
    manifest = load_manifest(sources, directory)
    raw = pdf_from_manifest(sources, directory, manifest)
    observed = digest(raw)
    expected = manifest["artifacts"]["candidate.pdf"]
    require(observed == expected, "candidate.artifact_digest",
            f"{directory}/candidate.pdf", observed, expected)
    return manifest, raw


def load_candidate(sources, directory, *, verify_sources=False):
    manifest = load_manifest(sources, directory)
    where = f"{directory}/manifest.json"
    for name, expected in manifest["artifacts"].items():
        require(isinstance(name, str) and "/" not in name, "candidate.artifact_name", where, name,
                "a flat artifact filename")
        location = f"{directory}/{name}"
        observed = digest(sources.read(location))
        require(observed == expected, "candidate.artifact_digest", location, observed, expected)
    raw = pdf_from_manifest(sources, directory, manifest)
    if verify_sources:
        for name, checksum in field(manifest, "sources", where, dict).items():
            current = digest(sources.read(name))
            require(current == checksum, "candidate.source_digest", name, current, checksum, "BLOCKED")
    return manifest, raw


def authorize(manifest, reviewer, approval, where):
    bound = {key: manifest[key] for key in ("candidate_id", "pdf_sha256", "pages")}
    dates = []
    for label, record in (("review", reviewer), ("approval", approval)):
        require(isinstance(record, dict) and all(record.get(key) == value for key, value in bound.items()),
                f"assembly.{label}_identity", where, record, bound, "BLOCKED")
        for key in ("date", "name"):
            require(isinstance(record.get(key), str) and bool(record[key].strip()),
                    f"assembly.{label}_record", where, record.get(key), f"nonempty {key}", "BLOCKED")
        try:
            recorded = date.fromisoformat(record["date"])
        except ValueError:
            recorded = None
        require(recorded is not None and recorded.isoformat() == record["date"],
                f"assembly.{label}_date", where, record["date"], "an ISO YYYY-MM-DD date", "BLOCKED")
        dates.append(recorded)
    require(dates[0] <= dates[1], "assembly.approval_date", where,
            approval["date"], f"on or after review date {reviewer['date']}", "BLOCKED")
    require(reviewer.get("status") in {"PASS", "WARNING"} and reviewer.get("independent") is True
            and approval.get("status") == "APPROVED" and reviewer["name"].strip().casefold() != approval["name"].strip().casefold(),
            "assembly.approval", where, [reviewer.get("status"), approval.get("status")],
            "independent PASS or WARNING plus separate authorizing owner", "BLOCKED")
    require(approval.get("review_record_sha256") == digest(json_bytes(reviewer)),
            "assembly.review_record_digest", where, approval.get("review_record_sha256"),
            digest(json_bytes(reviewer)), "BLOCKED")
    if manifest["validation_status"] == "WARNING" or reviewer.get("status") == "WARNING":
        require(approval.get("accepts_warnings") is True
                and isinstance(approval.get("warning_resolution"), str) and approval["warning_resolution"].strip(),
                "assembly.warnings", where, approval.get("warning_resolution"),
                "expressly accepted warnings with a recorded resolution", "BLOCKED")


def assemble(specification, output, *, preview):
    from .handoff import verify_review

    path(output, kind="new")
    sources = Sources()
    spec = sources.json(specification)
    require(type(spec.get("schema_version")) is int and spec["schema_version"] == 1,
            "assembly.schema", specification, spec.get("schema_version"), 1, "BLOCKED")
    config = field(spec, "config", specification, str)
    profile = load_profile(sources, config, spec.get("book_layout"), spec.get("typography"))
    edition = field(spec, "edition_id", specification, str)
    entries = field(spec, "candidates", specification, list)
    reports = []
    actual = []
    expected = list(range(1, profile.pages + 1))
    with pdf.open() as entire:
        for entry in entries:
            directory = field(entry, "directory", specification, str)
            manifest, raw = load_candidate(sources, directory, verify_sources=not preview)
            quality = recorded_quality(sources, manifest, directory)
            if not preview:
                require(quality is not None and quality["mode"] == "final-print",
                        "assembly.production_quality", directory, quality,
                        "an explicit final-print candidate", "BLOCKED")
                current_config = digest(sources.read(profile.config_path))
                recorded_config = manifest["sources"].get(profile.config_path)
                require(recorded_config == current_config, "assembly.configuration_digest",
                        directory, recorded_config, current_config, "BLOCKED")
            pages = field(manifest, "pages", directory, list)
            valid_pages(pages, profile.pages, directory)
            actual.extend(pages)
            require(manifest.get("edition_id") == edition and
                    json_bytes(manifest.get("profile")) == json_bytes(asdict(profile)),
                    "assembly.edition", directory, manifest.get("edition_id"), edition, "BLOCKED")
            require(manifest.get("validation_status") in {"PASS", "WARNING"}, "assembly.preflight",
                    directory, manifest.get("validation_status"), "PASS or WARNING", "BLOCKED")
            evidence = {int(page): data for page, data in manifest["evidence"].items()}
            report = inspect_pdf(raw, directory, profile, pages, evidence,
                                 quality=quality).result()
            require(report["status"] in {"PASS", "WARNING"}, "assembly.pdf_validation", directory,
                    [finding for finding in report["findings"] if finding["status"] in {"FAIL", "BLOCKED"}],
                    "current technical checks pass")
            require(preview or report["status"] == manifest["validation_status"], "assembly.stale_preflight",
                    directory, manifest["validation_status"], report["status"], "BLOCKED")
            reports.append((entry, directory, manifest, report["status"]))
            with open_pdf(raw, directory) as unit:
                entire.insert_pdf(unit)
        valid_pages(actual, profile.pages, specification)
        missing = sorted(set(expected) - set(actual))
        if preview:
            for index, physical in enumerate(actual):
                entire[index].insert_text((18, 19), f"PREVIEW - physical page {physical}",
                                          fontsize=9, color=(0.75, 0, 0))
            entire.set_metadata({"title": "PREVIEW - incomplete or unapproved"})
        else:
            require(not missing, "assembly.missing", specification, missing, [],
                    "BLOCKED")
            require(profile.confirmed_market, "assembly.marketplace", specification,
                    "pending owner confirmation", "confirmed configured marketplace", "BLOCKED")
            for entry, directory, manifest, current_preflight in reports:
                review_path = field(entry, "review", directory, str)
                reviewer = sources.json(review_path)
                approval = sources.json(field(entry, "approval", directory, str))
                authorize(manifest, reviewer, approval, directory)
                verify_review(sources, manifest, reviewer, review_path, directory,
                              owner_name=approval["name"], current_preflight=current_preflight)
                require(not reviewer.get("synthetic") and not approval.get("synthetic"), "assembly.synthetic",
                        directory, "synthetic record", "production evidence", "BLOCKED")
            metadata = field(spec, "metadata", specification, dict)
            require(all(key in {"title", "author", "subject", "keywords"} and isinstance(value, str)
                        for key, value in metadata.items()), "assembly.metadata", specification,
                    metadata, "explicit supported PDF metadata")
            entire.set_metadata(metadata)
        raw = entire.tobytes(no_new_id=True, garbage=3, deflate=True)
    write_output(output, raw)
    return dict(status="PREVIEW" if preview else "ASSEMBLED", pages=actual, missing_pages=missing,
                pdf_sha256=digest(raw), output=output)
