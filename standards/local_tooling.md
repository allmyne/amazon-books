# Local tooling

Inventory verified on December 5, 2026 in the Work shell on an Intel Mac running macOS 14.7.2. Versions record this session and may differ on another laptop. Executable versions were obtained from the local shell. Import checks used the active Python 3 interpreter in isolated mode. This excludes user site packages and does not cover other interpreters or environments.

## Available on the laptop through Work

| Tool | Version | Production uses |
|---|---|---|
| Apple Git | 2.39.5 (Apple Git-154) | Repository status, diffs and revision inspection |
| Python | 3.14.7 | File operations, layout math, validation, archive inspection and metadata extraction |
| pip, venv, ensurepip | pip 26.2.1, venv and ensurepip bundled with Python | Dependency and environment management after owner approval. Imports and venv help verified. No environment creation tested. |
| Info-ZIP zip and unzip, bsdtar | 3.0, 6.00, 3.5.3 | Archive listing and integrity checking. Validate member paths and link types before extraction. |
| SHA-256 tooling | shasum 6.04, GNU sha256sum 9.11, OpenSSL 3.6.3, Python hashlib | File identity, asset deduplication and checksum verification |
| sips, ImageMagick | sips-311, ImageMagick 7.1.2-30 Q16-HDRI | Image dimensions, conversion, cropping, resizing and previews |
| Pillow, NumPy, OpenCV | 12.1.1, 2.4.3, 4.13.0.92 | Raster operations, pixel measurements and comparisons |
| PyMuPDF, ReportLab | 1.27.2.3, 4.5.0 | PDF geometry and object inspection, extraction, rendering and precisely sized PDF composition |
| Poppler | 26.08.0 | pdfinfo (page boxes), pdfimages (embedded raster extraction and resolution), pdftotext (embedded text), pdffonts (font inspection), pdftoppm and pdftocairo (rendering), pdfseparate and pdfunite (split and merge) |
| Ghostscript | 10.07.1 | Secondary PDF rendering and conversion when justified. Recheck the converted output before relying on it. |
| jq and Python json.tool | jq 1.8.2, json.tool bundled with Python | Parse and format JSON. Syntax validity alone does not establish schema or print compliance. |
| Ruby and Psych | Ruby 3.0.3p157, Psych 3.3.2 | YAML parsing and deterministic assertions with safe loading |
| Fontconfig and ttx | Fontconfig 2.18.3, ttx 4.63.0 | Inspect font metadata and OpenType tables for permitted font inputs. ttx is available as a CLI even though FontTools cannot be imported in the active Python interpreter. |
| librsvg | rsvg-convert 2.62.3 | SVG rasterization or conversion, subject to font and renderer differences |
| Other tools | FFmpeg 9.0.1, Node.js 24.9.0, file 5.41, ripgrep 16.0.0, xmllint using libxml 2.9.13 | Media conversion, data checks, type identification, repository searches and XML inspection |
| Other macOS utilities | textutil, qlmanage and xattr found on PATH | Document conversion, Quick Look and extended attributes. Versions and production behavior were not probed. |

An in-memory smoke test passed ZIP read/write and checksum verification, a Pillow PNG round trip, ReportLab PDF creation, and PyMuPDF page geometry, text extraction and page rendering. No book assets were used. For existing PDFs, prefer direct object extraction when available. Render separately for visual inspection.

## Unavailable in this session

- **CLI not on PATH** — Git LFS, qpdf, MuPDF mutool, otfinfo, Inkscape, resvg, libvips and Pandoc.
- **Not importable in the active isolated Python** — pypdf, python-docx, PyYAML, FontTools, CairoSVG, pycairo, lxml and jsonschema. Ruby Psych provides YAML parsing, ttx provides font inspection, and rsvg-convert provides a local SVG renderer.
- **Capability limits** — The session has no verified dedicated DOCX round-trip workflow or comprehensive PDF/X conformance validator. Native text and image extraction depend on what each PDF actually embeds.

The inventory confirms tools exposed by the local macOS shell. No separate set of production executables was verified as agent-only. Hosted AI and attachment services are separate from local executables and are outside this inventory. A tool not found in the checked PATH or interpreter could exist in an environment that was not inspected.

## Future dependency baseline

- **Required capabilities for the proposed engine** — Git and a supported Python 3 interpreter. Use the standard library for filesystem operations, ZIP, SHA-256, JSON and layout arithmetic. Start with Pillow for raster work, PyMuPDF for PDF inspection and rendering, and ReportLab for precise PDF composition. These are candidate baseline dependencies. Pin a compatible set and verify it with the pilot before adopting it.
- **Conditional dependencies** — Add PyYAML only if the engine needs a Python YAML parser for the shared standards. Add FontTools only if programmatic font inspection is necessary. Add python-docx only if editable DOCX output is approved and required.
- **Optional alternatives and second checks** — Poppler, ImageMagick, librsvg, Ghostscript, fontconfig and jq can be useful where installed. Treat Git LFS as an asset-storage decision that requires owner approval.

## Portability and verification

Run capability checks from the authorized repository, using the interpreter intended for production. Example commands are read-only.

```sh
git --version
python3 --version
python3 -I -B -m pip --version
python3 -I -B -m venv --help
python3 -I -B -c 'from importlib.metadata import version; import PIL, pymupdf, reportlab; print({x: version(x) for x in ("Pillow", "PyMuPDF", "reportlab")})'
command -v git-lfs pdfinfo pdfimages pdftotext pdffonts magick rsvg-convert
pdfinfo -v
magick -version
```

Check the version of each optional executable independently. Repeat the smoke test using memory or an authorized project test location and confirm archive inventory, matching checksums, raster dimensions, PDF page boxes, embedded content and representative rendering. Use explicit font files with known licenses and compare line breaks, glyphs and geometry across platforms. macOS sips and textutil are platform-specific. Checksum CLI names and archive flags vary. Font discovery, Python package builds, image delegates, SVG interpretation and PDF rendering can differ between Intel, Apple Silicon, Windows and Linux.

Work runs under the root workspace restrictions. Scope all file operations to the selected repository, avoid external symlink targets and keep temporary outputs within the authorized workspace. Local tool availability does not imply network access. The earlier Work attachment transfer could not resolve its download host. Processing files already placed inside the repository is a separate capability. Installation and expanded access were not used for this inventory.
