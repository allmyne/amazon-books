# Local book production engine

Run the offline engine from the authorized physical repository root. Start a non-login shell where supported. Explicitly initialize the shell in the selected workspace and verify its physical path as required by [AGENTS.md](../AGENTS.md). All CLI file arguments are project-relative and all output names must be new. The filesystem layer requires a POSIX Python with descriptor-relative directory and no-follow support. Use the existing ignored `tmp/` directory or another authorized project build location. Create the parent directory inside the verified workspace if needed.

## Command reference

| Command | Purpose |
|---|---|
| `python3 -B -m tools.book_engine environment` | Report the Python, imaging, PDF and YAML runtime versions. |
| `python3 -B -m tools.book_engine geometry --config BOOK [--book-layout RULES] [--typography RULES]` | Resolve paperback geometry and detect conflicting edition and book rules. |
| `python3 -B -m tools.book_engine inspect-image IMAGE [--size-pt WIDTH HEIGHT] [--provenance JSON]` | Inspect native raster dimensions, color, profile, transparency and PPI at placement. |
| `python3 -B -m tools.book_engine render --config BOOK --layout LAYOUT --content COPY --output NEW_DIR [--book-layout RULES] [--typography RULES] [--quality draft\|detailed-review\|final-print] [--guides] [--dpi N]` | Produce a versioned candidate, actual-PDF previews and preflight evidence. |
| `python3 -B -m tools.book_engine validate --config BOOK --candidate DIR [--report NEW_DIR]` | Verify exact source and artifact hashes and rerun candidate technical checks. Supply the same book rule arguments used at render. |
| `python3 -B -m tools.book_engine validate --config BOOK --pdf FILE --pages 2 3 [--report NEW_DIR]` | Inspect a PDF with explicit physical page indices. The report marks production inputs as unavailable when it only has the PDF. |
| `python3 -B -m tools.book_engine verify-candidate DIR [--verify-sources]` | Verify recorded bundle hashes and optionally check that the corresponding source revisions still match. |
| `python3 -B -m tools.book_engine prepare-handoff REQUEST --output NEW_JSON` | Bind the existing candidate manifest to versioned review evidence and replay PDF-derived previews. |
| `python3 -B -m tools.book_engine verify-handoff HANDOFF` | Independently reverify the handoff, current dependencies and exact PDF-derived previews. |
| `python3 -B -m tools.book_engine assemble SPEC --preview --output NEW_PDF` | Assemble a visible preview from ordered candidates. Report omitted physical pages. |
| `python3 -B -m tools.book_engine assemble SPEC --publish --output NEW_PDF` | Require an exact complete ordered interior, current sources, technical evidence, a confirmed configured marketplace and separate checksum-bound review and owner records. |

The command line writes structured JSON to stdout. Exit code 1 means `FAIL`, 2 means `BLOCKED`, and 0 covers successful operations and `WARNING`. A successful render records technical findings even when independent or visual evidence remains open. A render that reaches PDF inspection and fails retains the candidate and both reports for debugging. Invalid inputs encountered before rendering produce a structured finding on stdout. Publishing assembly will reject a failed candidate.

## Reproduce the synthetic run

These commands assume a verified project root and a new destination under `tmp/`. The fixture generator creates abstract artwork, dummy text and an installed test-font copy. Its generated JSON files are runnable examples of the input formats.

```sh
d=tmp/book-engine-example
python3 -B -m tools.tests.synthetic "$d"
python3 -B -m tools.book_engine inspect-image "$d/art.png" --size-pt 882 666
python3 -B -m tools.book_engine render --config "$d/book.json" --layout "$d/layout.json" --content "$d/content.json" --output "$d/candidate" --guides
python3 -B -m tools.book_engine validate --config "$d/book.json" --candidate "$d/candidate" --report "$d/recheck"
python3 -B -m tools.book_engine verify-candidate "$d/candidate" --verify-sources
python3 -B -m tools.book_engine assemble "$d/assembly.json" --preview --output "$d/preview.pdf"
python3 -B -m unittest discover -s tools/tests -v
```

Open `candidate/candidate.pdf`, `candidate/spread.png`, `candidate/spread-guides.png`, `candidate/preflight.txt` and `candidate/manifest.json`. This example contains physical pages 2 and 3 of a dummy 24-page edition. The preview prints a visible label on every included page. Publishing mode returns `assembly.missing` for the dummy input. The test suite also checks publishing rejection with all 24 pages present and review records absent.

## Input and output contracts

| Layer | Source |
|---|---|
| Studio requirements | The engine reads [amazon_kdp_checks.yaml](../standards/amazon_kdp_checks.yaml). Studio prose and review policies govern human checks. |
| Edition | The existing JSON-formatted book configuration, including `book_config.yaml` in the first book. Pass the applicable book-wide layout and typography YAML when recorded. |
| Editorial | JSON with `schema_version: 1` and `blocks`, a mapping from stable block IDs to the exact editable text. In production, establish the versioned content file as the single authoritative typesetting source. Requirements and review notes can link to block IDs. Historical transcriptions remain source evidence. |
| Artwork | An immutable opaque single-page raster or continuous facing-page panorama, plus any authorized reusable component rasters and declared provenance. |
| Unit layout | JSON with `schema_version: 1`, `edition_id`, `unit`, ordered physical `pages`, `metadata`, `background`, `fonts`, `styles`, `elements` and `folios`. |
| Candidate | A new directory carrying the exact exported PDF, JSON and text technical reports, page previews, optional guide PNGs, a spread preview when relevant, and a SHA-256 manifest. |
| Independent review and owner approval | Separate records outside the generated bundle. The producer supplies the exact PDF, previews and required standards, visual references and neighbor versions under the [review policy](../standards/review_policy.md). |

The edition declares `marketplace`, `locale`, `reading_direction`, `ink_paper`, `interior_pages`, `bleed`, `trim_in`, `single_pdf_page_in`, `safe_from_trim_in`, `raster_ppi_target`, `body_pt_target` and `heading_pt_target`. An explicit `publication_format` must be `paperback` if present. KDP values come from the studio manifest, including the supported print-option band, processed count, bleed, margins, type minimum, image minimum and graphic line minimum. The matching profile is an English, left-to-right, portrait KDP.com preset paperback with full or no bleed. Custom sizes, unsupported languages, formats and other marketplaces return `BLOCKED`. A pending first-book marketplace allows technical work against the existing KDP.com rules and blocks publishing assembly.

### Unit layout fields

- `pages` is one physical page or an even page followed by the adjacent odd page. Physical page numbering is 1-based. `metadata` takes any explicitly supplied `title`, `author`, `subject` and `keywords`.
- `background` requires `path`. The decoder accepts single-image PNG, JPEG, TIFF, WebP, BMP and GIF inputs. It can carry structured `provenance` and an explicit four-integer `crop_px` in source-pixel edges. Preview and PDF output retain checksums of the actual source bytes. Supply a new traceable derivative if external artwork extension or background resizing is needed.
- `fonts` maps `Family/weight` to `path`, `version`, `license` and `embedding_permitted`. Use a repository-relative static TrueType file with the embedding rights established for the edition. The engine additionally rejects OS/2 embedding restrictions incompatible with vector font subsetting. Store the applicable font license evidence with the book.
- `styles` maps style names to `family`, `weight`, `size_pt`, `line_spacing_pt`, `paragraph_spacing_pt`, `align` (`left`, `center`, `right`) and `color` (`#RRGGBB`). The engine wraps on words with live font advances, honors paragraph breaks, and checks extracted copy and boxes in the PDF.
- All `elements` have `kind`, `space` and `box`. With `space: page`, specify `page`. With `space: spread`, the box determines the page and must fit wholly on one side. Text kinds are `text`, `heading`, `body`, `bubble` and `label`, with `block` and `style`. Decorative bubble art can be integrated into the background. `checklist` uses ordered `items` of block IDs, `style`, `checkbox_pt`, `gap_pt`, `stroke_pt` and `color`. `checkbox` and `writing_line` take `stroke_pt` and `color`. `image` requires `path` and optionally `provenance`. Transparent images require explicit `flatten_to_background: true`, and component raster size changes require `allow_resample: true`. Images paint over the background in listed order, followed by vector controls and live text.
- `folios` maps each physical page number string to `mode: badge` or `mode: omit`. Omission requires a `reason`. A badge takes an image `path`, physical `size_pt`, `offset_from_safe_pt` in outside and bottom order, `numeral_box_pt` relative to the badge, a centered `style` and the same component flags as `image`. A visible `label` differing from the physical page number also requires a reason. The complete badge stays inside the safe rectangle and its numeral remains live type.

### Geometry and raster operations

Boxes use `[left, top, right, bottom]` edges in PDF points measured from the exported canvas top left. One inch is exactly 72 points. Spread x begins at the left export edge and the split is one physical page width from that edge. Even pages have outside bleed on the left. Odd pages have outside bleed on the right. Top and bottom bleed are symmetric. Trim and safe guides use those mirrored boxes and the stricter of the applicable studio and edition minimums. The PDF uses exact physical dimensions. A numerical comparison precision of 0.001 pt or PPI only covers inspection precision.

The background crop, if declared, precedes the panorama split. Equal integer pixel slices share the exact source seam. Up to one horizontal pixel of quantization is allowed in the raster aspect check. A 6.125-inch page at 300 PPI has an ideal width of 1,837.5 pixels and uses a whole-pixel raster allocation without changing the PDF width. A deliberate crop can remove important content and requires visual review. The engine reports native and placed dimensions, crop and resampling. PPI is reported at actual placement. Interpolation does not add original detail. The renderer composites transparent decorative components over known opaque artwork, then writes a single opaque raster per physical page. Text and simple interactions are separate live PDF objects.

### Validation, review and release

- `preflight.json` contains measurements, rule IDs, locations, observed and expected values, and an automated disposition. `preflight.txt` summarizes the automated total and incomplete evidence. The report shows any technical failures even if missing evidence sets the aggregate to `BLOCKED`.
- The manifest binds the versioned source snapshots, illustration, content, layout, configuration, embedded font inputs, PDF, proof outputs, preview settings and technical disposition. `candidate_id` is SHA-256 of canonical manifest JSON with that field excluded. Material input changes generate a new identity even when they happen to render the same pixels. Reusing an old bundle for publishing requires its source hashes to match.
- An assembly JSON object includes `schema_version: 1`, `edition_id`, `config`, optional `book_layout` and `typography`, and an ordered `candidates` list. Each entry has `directory`; publishing additionally requires `review` and `approval` project paths and, at the assembly level, explicit `metadata`.
- Review and approval records each identify `candidate_id`, `pdf_sha256`, `pages`, `name`, `date` and `status`. Review adds `independent: true` and the status `PASS` or `WARNING`. Both dates use `YYYY-MM-DD` and approval must be dated on or after the review. The owner uses `APPROVED` and supplies `review_record_sha256`, the SHA-256 of the review object serialized as sorted, UTF-8 JSON with two-space indentation and a trailing newline. If a review or preflight warning remains, owner approval includes `accepts_warnings: true` and a `warning_resolution`. Publishing also requires the full independent report and its current dependency-bound handoff as described in the [studio workflow](../standards/production_workflow.md#review-and-approval-records). Technical and synthetic evidence cannot grant approval. The engine checks artifact identity and gate consistency. The studio establishes reviewer independence and owner authority outside the software.
- A candidate technical pass supports review. Physical proof, KDP Previewer and owner release authorization remain separate steps. No review or human approval is emitted by the engine.

## Environment and limits

Verified on Intel macOS 14.7.2 with Python 3.14.7, Pillow 12.1.1, PyMuPDF 1.27.2.3, ReportLab 4.5.0 and Ruby 3.0.3 with Psych 3.3.2. The standard library handles JSON, path checks, precision and hashes. Ruby/Psych parses the studio checks and book-wide YAML using safe loading and checks for duplicate scalar keys. Its fixed subprocess arguments use a filtered installed-tool PATH, exclude Ruby startup hooks and run from the verified project root. Poppler and ImageMagick are optional cross-checks. The engine makes no network requests and installs nothing.

For another laptop, use an authorized equivalent runtime and licensed font files, run the environment command, then run the test suite and the synthetic workflow. Confirm geometry, live type, measured PPI and visual differences. Render bytes and previews can differ with library, renderer or font versions. Record the toolchain and generate fresh candidate identity and review evidence after a change.

The typesetter handles unshaped left-to-right copy and static TrueType fonts. It has no automatic font fallback, discretionary hyphenation, rich-text runs inside a block, variable font support, complex shaping or WYSIWYG editor. The raster pipeline produces RGB; color-profile conversion, CMYK proofing, paint order or clipping analysis for arbitrary imported PDFs, and full PDF/X conformance are outside the verified capability. Text and other essential details baked into artwork, print marks, legibility, visual seams, overlap and correctness of a finished printed piece require visual checks. Source and PDF checks are limited to the supported profile. Opaque page backgrounds supply full-canvas coverage even for no-bleed units; use a white synthetic or authored backdrop for an intentionally white page. The engine exports optional guide overlays only as separate PNGs.

Paths use the selected checkout and reject traversal, symbolic links, special input files and existing output destinations. Engine I/O uses project-root directory descriptors, no-follow opens and exclusive creation, including when a file is replaced after the preliminary check. JSON and YAML are data. The local sandbox remains in effect. The manifest is content-integrity evidence and assumes trusted repository inputs and a locally controlled output directory. It is not a digital signature or authentication service.


## Production quality

Default renders use draft. Pass `--quality detailed-review` for closer review or `--quality final-print` after creative approval. See [the studio configuration](../standards/production_quality.json) for raster caps, JPEG quality and comparison targets. The engine never upsamples backgrounds to meet a review target. It keeps the original asset intact and records the source pixels, source effective density, placed grid and any resampling. For known resampled inputs, record the original placed density as `background.provenance.native_placed_ppi`. A final-print render rejects known native densities below the edition minimum. Review density policy leaves trim, type and placement checks in force.

The candidate manifest and subject identify the mode. JPEG review raster bytes are verified against the candidate evidence. Final-print uses the lossless raster integrity check and strict print density. Publishing rejects draft, detailed review and legacy candidates without an explicit mode, even when review and approval files exist.

Optional `tracking_pt` adjusts character spacing locally at the unchanged font size and participates in line-fit measurement. Tracking returns to its default after each affected line.

## Creative review packages

From the verified repository root, run the reusable comparison builder. Supply a candidate-specific assessment JSON containing `candidate_id`, `visual_quality`, `character_consistency`, `typography`, `composition`, `margin_improvements`, `intentional_content_changes` and `remaining_problems`.

```sh
python3 -B -m tools.book_engine.visual_review CANDIDATE_DIR ASSESSMENT_JSON --output NEW_DIR
python3 -B -m tools.book_engine.visual_review CANDIDATE_DIR ASSESSMENT_JSON --originals MAPPING_JSON --quality detailed-review --output ANOTHER_NEW_DIR
```

With a mapping, provide `unit`, `inventory` (the repository-relative CSV asset inventory path) and `originals`. Key originals by all expected `page-NNN.png` names and, for two pages, `spread.png`. Each entry has a repository-relative `path`. PDF entries also supply zero-based ordered `pdf_pages` for the displayed views. For example, see the [pilot mapping](../books/my_imaginary_space_travel_journal/spreads/P04_P05/references/visual-review.json). Omit the mapping for a unit without matching artwork. Record why a source is absent or not applicable in the assessment.

The command checks the exact candidate PDF and canonical manifest, then replays the PDF at the recorded DPI and checks the preview hashes. Both sheets are rendered locally. Output contains the PDFs and an evidence and size index. If a historical image does not match the page proportions, the tool fits it proportionally, labels it unregistered and places geometry guides on the registered candidate. A creative-only archival snapshot can be used to replay a comparison. The independent handoff and publishing commands still require the complete candidate and the current source, review and approval evidence.

Refresh a local book dashboard from its production tracker and briefs:

```sh
python3 -B -m tools.book_engine.dashboard books/my_imaginary_space_travel_journal
```
