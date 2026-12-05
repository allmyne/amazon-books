"""Interpret authoritative book settings and a supported KDP rules profile."""

from dataclasses import dataclass
from decimal import Decimal
import os
from pathlib import Path
import subprocess

from .geometry import EPS, PT, Geometry, equal, number, rectangle
from .workspace import EngineError, ROOT, components, field, json_object, require, verify_workspace

CHECKS = "standards/amazon_kdp_checks.yaml"
YAML = """
require 'psych'
require 'json'
text = STDIN.read
stream = Psych.parse_stream(text)
abort "Expected one YAML document" unless stream.children.length == 1
visit = lambda do |node|
  if node.is_a?(Psych::Nodes::Mapping)
    keys = node.children.each_slice(2).map(&:first)
    abort "Expected unique scalar YAML mapping keys" unless keys.all? { |key| key.is_a?(Psych::Nodes::Scalar) } &&
      keys.map(&:value).uniq.length == keys.length
  end
  (node.children || []).each { |child| visit.call(child) }
end
visit.call(stream)
parsed = Psych.safe_load(text, permitted_classes: [], permitted_symbols: [], aliases: false)
STDOUT.write(JSON.generate(parsed))
"""


def run_ruby(*args, **options):
    verify_workspace()
    # Find the installed Ruby on PATH without inheriting Ruby startup hooks,
    # custom library paths, or dependency-manager settings.
    search = os.environ.get("PATH", os.defpath).split(os.pathsep)
    installed_paths = [entry for entry in search if os.path.isabs(entry)
                       and not Path(os.path.normpath(entry)).is_relative_to(ROOT)]
    require(installed_paths, "environment.ruby_path", "PATH", "no eligible directories",
            "absolute installed-tool search directories", "BLOCKED")
    return subprocess.run(["ruby", "--disable-gems", "-EUTF-8:UTF-8", *args],
                          cwd=ROOT, env={"PATH": os.pathsep.join(installed_paths)},
                          capture_output=True, timeout=15, **options)


def yaml(sources, name):
    try:
        result = run_ruby("-e", YAML, input=sources.read(name), check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise EngineError("environment.yaml", name, str(error), "working Ruby/Psych", "BLOCKED") from error
    require(result.returncode == 0, "input.yaml", name,
            result.stderr.decode(errors="replace").splitlines()[:1], "safe YAML parsed by Ruby Psych")
    return json_object(result.stdout, name)


def points(value):
    return float(Decimal(str(value)) * PT)


@dataclass(frozen=True)
class Profile:
    geometry: Geometry
    pages: int
    minimum_ppi: float
    recommended_max_ppi: float
    target_ppi: float
    minimum_font: float
    minimum_line: float
    body_target: float
    heading_target: tuple
    confirmed_market: bool
    config_path: str
    layout_path: str | None
    typography_path: str | None


def load_profile(sources, config_path, layout_path=None, typography_path=None):
    config_path = "/".join(components(config_path))
    layout_path = "/".join(components(layout_path)) if layout_path is not None else None
    typography_path = "/".join(components(typography_path)) if typography_path is not None else None
    config = sources.json(config_path)
    checks = yaml(sources, CHECKS)
    require(checks.get("schema_version") == 1, "kdp.rules_version", CHECKS,
            checks.get("schema_version"), 1, "BLOCKED")
    market = field(config, "marketplace", config_path, str)
    require(market in {"kdp_com", "pending_owner_confirmation"}, "kdp.marketplace", config_path,
            market, "kdp_com or pending_owner_confirmation for technical evaluation", "BLOCKED")
    direction = field(config, "reading_direction", config_path, str)
    locale = field(config, "locale", config_path, str)
    require(direction == "ltr" and locale.split("-")[0] == "en", "kdp.language",
            config_path, [direction, locale], "English left-to-right", "BLOCKED")
    require(config.get("publication_format", "paperback") == "paperback", "kdp.format", config_path,
            config.get("publication_format"), "paperback", "BLOCKED")
    trim = field(config, "trim_in", config_path, list)
    require(len(trim) == 2, "geometry.trim", config_path, trim, "two inch dimensions")
    for value in trim:
        number(value, config_path, 0.01)
    require(trim[0] < trim[1], "geometry.orientation", config_path, trim, "portrait", "BLOCKED")
    group = next((entry for entry in checks["trim"]["marketplace_profiles"]["kdp_com"]["trim_groups"]
                  if trim in entry["sizes"]), None)
    require(group is not None, "kdp.trim", config_path, trim, "a documented KDP.com preset", "BLOCKED")
    ink = field(config, "ink_paper", config_path, str)
    band = group["page_ranges"].get(ink)
    require(isinstance(band, list), "kdp.ink_paper", config_path, ink,
            "an available print option for this trim", "BLOCKED")
    pages = field(config, "interior_pages", config_path, int)
    require(pages > 0, "pagination.count", config_path, pages, "positive physical page count")
    rounded = pages + pages % 2
    require(band[0] <= rounded <= band[1], "kdp.page_count", config_path, rounded, band)
    interior = checks["interior"]
    bleed_mode = field(config, "bleed", config_path, str)
    require(bleed_mode in {"full", "none"}, "kdp.bleed", config_path, bleed_mode,
            "full or none", "BLOCKED")
    bleed = interior["bleed"]["trim_extension_each_of_top_bottom_outside"] if bleed_mode == "full" else 0
    margins = interior["margin_min"]
    inside = next(item["min"] for item in margins["inside_by_processed_page_count"]
                  if item["range"][0] <= rounded <= item["range"][1])
    safe = number(field(config, "safe_from_trim_in", config_path, (int, float)), config_path)
    layout = yaml(sources, layout_path) if layout_path else {}
    center = number(field(layout, "essential_content_min_combined_center_exclusion_in", layout_path,
                          (int, float)), layout_path) if layout_path else 2 * safe
    geometry = Geometry(points(trim[0]), points(trim[1]), points(bleed), points(safe), points(inside),
                        points(margins["outer_edges"]["bleed" if bleed else "no_bleed"]), points(center))
    for page in (2, 3):
        rectangle(geometry.safe(page), config_path)
    expected_pdf = geometry.width, geometry.height
    compare_points(field(config, "single_pdf_page_in", config_path, list), expected_pdf, config_path)
    ppi = number(field(config, "raster_ppi_target", config_path, (int, float)), config_path, 1)
    body = number(field(config, "body_pt_target", config_path, (int, float)), config_path)
    headings = field(config, "heading_pt_target", config_path, list)
    font_min = interior["font_size_min"]
    min_ppi = checks["pdf_assets"]["required"]["raster_min_effective_ppi"]
    require(len(headings) == 2 and font_min <= number(headings[0], config_path)
            <= number(headings[1], config_path) and body >= font_min and ppi >= min_ppi,
            "geometry.targets", config_path, [headings, body, ppi], [font_min, min_ppi])
    if layout_path:
        compare_points(field(layout, "trim_in", layout_path, list),
                       (geometry.trim_width, geometry.trim_height), layout_path)
        compare_points(field(layout, "single_pdf_page_in", layout_path, list), expected_pdf, layout_path)
        compare_points(field(layout, "panoramic_canvas_in", layout_path, list),
                       (2 * geometry.width, geometry.height), layout_path)
        expected_bleed = dict(top=bleed, bottom=bleed, outer=bleed, inner=0)
        coordinates = field(layout, "coordinates", layout_path, dict)
        require(layout.get("bleed_in") == expected_bleed
                and layout.get("essential_content_safe_from_trim_in") == safe
                and layout.get("raster_target_ppi_at_placement") == ppi
                and coordinates.get("units") == "pt" and coordinates.get("origin") == "top_left",
                "geometry.conflict", layout_path, layout, "consistent bleed, safe margin, PPI and coordinate units")
        for key, expected in {
            "safe_rect_ltr_even": geometry.safe(2), "safe_rect_ltr_odd": geometry.safe(3),
            "panoramic_safe_exclusion_x": geometry.gutter,
        }.items():
            actual = field(coordinates, key, layout_path, list)
            require(equal([number(value, layout_path) for value in actual], expected),
                    "geometry.conflict", f"{layout_path}:{key}", actual, expected)
        split = coordinates.get("panorama_split_x")
        require(abs(number(split, layout_path) - geometry.width) <= EPS,
                "geometry.conflict", layout_path, split, geometry.width)
    if typography_path:
        type_rules = yaml(sources, typography_path)
        require(type_rules.get("body_target_pt") == body and type_rules.get("main_heading_target_pt") == headings,
                "typography.conflict", typography_path, type_rules, [body, headings])
    return Profile(geometry, pages, min_ppi, checks["pdf_assets"]["recommendations"]["raster_max_effective_ppi"],
                   ppi, font_min, checks["pdf_assets"]["other_kdp_design_guidance"]["graphic_line_min_pt"],
                   body, tuple(headings), market == "kdp_com", config_path, layout_path, typography_path)


def compare_points(inches, expected, where):
    require(equal([points(number(value, where)) for value in inches], expected),
            "geometry.conflict", where, inches, tuple(value / PT for value in expected))
