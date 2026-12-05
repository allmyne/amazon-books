"""Bind independent review inputs to an existing candidate manifest."""

from dataclasses import asdict

from .assembly import load_candidate
from .configuration import load_profile
from .layout import valid_pages
from .preflight import inspect_pdf
from .quality import recorded_quality
from .review_artifacts import previews
from .workspace import Sources, components, digest, field, json_bytes, path, require, write_output

STUDIO = (
    "standards/amazon_kdp_rules.md",
    "standards/amazon_kdp_checks.yaml",
    "standards/studio_rules.md",
    "standards/quality_standards.md",
    "standards/review_policy.md",
)
EVIDENCE = ("book_requirements", "unit_requirements", "visual_references",
            "adjacent_pages", "source_content")
CATEGORIES = {"technical", "editorial", "visual", "continuity"}
OUTCOMES = ("BLOCKED", "FAIL", "WARNING", "PASS")


def review_evidence(spec, where):
    evidence = {key: field(spec, key, where, (list, dict)) for key in EVIDENCE}
    for key, value in evidence.items():
        applicable = isinstance(value, list) and value and all(isinstance(item, str) for item in value)
        exempt = (key in {"visual_references", "adjacent_pages"} and isinstance(value, dict)
                  and set(value) == {"not_applicable"} and isinstance(value["not_applicable"], str)
                  and value["not_applicable"].strip())
        require(applicable or exempt, "handoff.evidence", where, key,
                "applicable evidence paths or a supported reason for inapplicability", "BLOCKED")
    return evidence


def build(sources, spec, where, *, current_preflight=None):
    for key in ("assignment", "book", "unit", "producer", "candidate", "config", "review_output"):
        value = field(spec, key, where, str)
        require(value.strip(), "handoff.input", where, key, "nonempty value", "BLOCKED")
    synthetic = field(spec, "synthetic", where, bool)
    questions = field(spec, "unresolved", where, list)
    require(all(isinstance(question, str) and question.strip() for question in questions),
            "handoff.questions", where, questions, "a list of unresolved questions")
    evidence = review_evidence(spec, where)
    directory = spec["candidate"]
    manifest, raw = load_candidate(sources, directory, verify_sources=True)
    require(spec["unit"] == manifest.get("unit"), "handoff.unit", where,
            spec["unit"], manifest.get("unit"), "BLOCKED")
    quality = recorded_quality(sources, manifest, directory)
    status = manifest.get("validation_status")
    require(status in {"PASS", "WARNING"}, "handoff.preflight", where, status, "PASS or WARNING", "BLOCKED")
    profile = load_profile(sources, spec["config"], spec.get("book_layout"), spec.get("typography"))
    require(json_bytes(asdict(profile)) == json_bytes(manifest.get("profile")), "handoff.profile",
            where, "different profile", "profile used for the candidate", "BLOCKED")
    pages = field(manifest, "pages", directory, list)
    valid_pages(pages, profile.pages, directory)
    artifacts = manifest["artifacts"]
    names = {f"page-{page:03}.png" for page in pages}
    if len(pages) == 2:
        names.add("spread.png")
    settings = field(manifest, "preview_settings", directory, dict)
    if field(settings, "guides", directory, bool):
        names.update(name.replace(".png", "-guides.png") for name in sorted(names))
    require(names <= artifacts.keys(), "handoff.previews", directory, sorted(names - artifacts.keys()),
            "all recorded PDF-derived previews", "BLOCKED")
    if current_preflight is None:
        evidence_by_page = {int(page): data for page, data in manifest["evidence"].items()}
        current_preflight = inspect_pdf(raw, f"{directory}/candidate.pdf", profile, pages,
                                       evidence_by_page, quality=quality).result()["status"]
    require(current_preflight in {"PASS", "WARNING"}, "handoff.pdf_validation", directory,
            current_preflight, "current technical checks pass")
    require(current_preflight == status, "handoff.stale_preflight", directory,
            status, current_preflight, "BLOCKED")
    replay = previews(raw, pages, profile.geometry, settings["guides"],
                      field(settings, "dpi", directory, int))
    for name, image in replay.items():
        require(digest(image) == artifacts[name], "handoff.preview_derivation",
                f"{directory}/{name}", artifacts[name], digest(image))

    report = f"{directory}/preflight.json"
    recorded_status = sources.json(report).get("status")
    require(recorded_status == status, "handoff.report", report, recorded_status, status)
    dependencies = set(STUDIO) | set(manifest["sources"])
    for paths in evidence.values():
        if isinstance(paths, list):
            dependencies.update(paths)
    inputs = {"/".join(components(name)): digest(sources.read(name)) for name in sorted(dependencies)}
    target = components(spec["review_output"])
    candidate_parts = components(directory)
    require(target[-1].endswith(".json") and target[:len(candidate_parts)] != candidate_parts
            and "/".join(target) not in inputs, "handoff.review_output", where, spec["review_output"],
            "a separate JSON report outside the candidate and reviewed inputs")
    return {
        "schema_version": 1,
        "request": spec,
        "candidate_id": manifest["candidate_id"],
        "edition_id": manifest["edition_id"],
        "pages": pages,
        "pdf": {"path": f"{directory}/candidate.pdf", "sha256": manifest["pdf_sha256"]},
        "previews": {f"{directory}/{name}": artifacts[name] for name in sorted(names)},
        "preflight": {"status": status, "path": report, "sha256": artifacts["preflight.json"]},
        "dependencies": inputs,
        "synthetic": synthetic,
    }


def create(specification, output):
    sources = Sources()
    spec = sources.json(specification)
    packet = build(sources, spec, specification)
    path(spec["review_output"], kind="new")
    require(components(output) != components(spec["review_output"]), "handoff.output",
            output, spec["review_output"], "separate handoff and review destinations")
    raw = json_bytes(packet)
    write_output(output, raw)
    return summary(packet, output, raw)


def verify(sources, location, *, current_preflight=None):
    raw = sources.read(location)
    packet = sources.json(location)
    spec = field(packet, "request", location, dict)
    current = build(sources, spec, location, current_preflight=current_preflight)
    require(packet == current, "handoff.stale", location, "recorded packet differs from current evidence",
            "handoff matching the exact candidate and review dependencies", "BLOCKED")
    return packet, digest(raw)


def summary(packet, output, raw):
    return dict(status="PASS", candidate_id=packet["candidate_id"], path=output,
                handoff_sha256=digest(raw), preflight_status=packet["preflight"]["status"],
                synthetic=packet["synthetic"])


def verify_command(location):
    sources = Sources()
    packet, _ = verify(sources, location)
    return summary(packet, location, sources.read(location))


def verify_review(sources, manifest, reviewer, review_path, directory, *, owner_name, current_preflight):
    location = field(reviewer, "handoff", review_path, str)
    packet, checksum = verify(sources, location, current_preflight=current_preflight)
    request = packet["request"]
    require(packet["candidate_id"] == manifest["candidate_id"]
            and components(request["candidate"]) == components(directory)
            and components(request["review_output"]) == components(review_path)
            and reviewer.get("handoff_sha256") == checksum
            and reviewer.get("book") == request["book"] and reviewer.get("unit") == request["unit"],
            "assembly.review_handoff",
            review_path, "handoff or destination mismatch", "exact candidate, handoff and report path", "BLOCKED")
    require(not packet["synthetic"], "assembly.synthetic", review_path, "synthetic handoff",
            "production evidence", "BLOCKED")
    require(reviewer["name"].strip().casefold() != request["producer"].strip().casefold()
            and isinstance(reviewer.get("review_context"), str) and reviewer["review_context"].strip(),
            "assembly.review_context", review_path, reviewer["name"],
            "a different reviewer with separate-context evidence", "BLOCKED")
    require(owner_name.strip().casefold() != request["producer"].strip().casefold(),
            "assembly.approval_context", review_path, owner_name,
            "an authorizing owner distinct from the recorded producer", "BLOCKED")
    findings = field(reviewer, "findings", review_path, list)
    for finding in findings:
        for key in ("category", "status", "rule", "location", "observed", "expected", "correction"):
            require(field(finding, key, review_path, str).strip(), "assembly.review_finding", review_path,
                    key, "nonempty evidence", "BLOCKED")
        require(finding["status"] in OUTCOMES, "assembly.review_outcome", review_path,
                finding["status"], OUTCOMES, "BLOCKED")
    require({finding["category"] for finding in findings} == CATEGORIES, "assembly.review_categories",
            review_path, "missing or unknown category", sorted(CATEGORIES), "BLOCKED")
    aggregate = next(status for status in OUTCOMES if any(item["status"] == status for item in findings))
    require(aggregate == reviewer["status"], "assembly.review_outcome", review_path,
            reviewer["status"], aggregate, "BLOCKED")
