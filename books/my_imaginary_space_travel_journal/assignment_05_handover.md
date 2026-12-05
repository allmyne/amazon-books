# Assignment 05 handover

Implemented the shared offline Python engine and exercised it on synthetic content. The [command reference](../../tools/README.md) contains the environment check, input contracts, reproduction steps and review protocol. The Assignment 04 checkpoint was present at `4c9d83f` and the working tree was clean at initialization. The Assignment 05 changes are in the working tree. Original assets and approved editorial sources were preserved.

## Implementation and local compatibility

| Layer | Implementation |
|---|---|
| Requirements and isolation | `tools/book_engine/workspace.py`, `configuration.py`, `geometry.py`. Project-scoped I/O, safe JSON and YAML parsing, KDP preset matching, and mirrored trim, bleed, safe and center bounds. |
| Source and layout | `images.py`, `typography.py`, `layout.py`. Native raster inspection, explicit crop, exact facing slices, TrueType metrics and glyph coverage, editable block IDs, line and checklist controls, and separate editable badge numerals. |
| Output | `render.py`, `review_artifacts.py`, `preflight.py`. Exact physical PDF pages with live type, opaque art and vector controls. PDF-derived PNG proofs and optional separate guide overlays. Structured and readable evidence, including raster and control checks against the actual PDF. |
| Candidate and interior | `assembly.py`, `cli.py`, package entry points. SHA-256 manifest and revalidation, explicit preview assembly, and review and owner checks before publishing assembly. |
| Evidence and project files | `tools/tests/synthetic.py`, `tools/tests/test_engine.py`, `tools/README.md`, root `README.md` and `ROADMAP.md`, this handover, book `README.md` and `production_status.yaml`. |

Verified on Intel macOS 14.7.2 with Python 3.14.7, Pillow 12.1.1, PyMuPDF 1.27.2.3, ReportLab 4.5.0 and Ruby 3.0.3 / Psych 3.3.2. Poppler 26.08.0 independently measured PDF boxes and checked font embedding and raster resolution. No dependency was installed. Core commands are `environment`, `geometry`, `inspect-image`, `render`, `validate`, `verify-candidate` and `assemble`.

## Verified geometry

Coordinates below are `[left, top, right, bottom]` in PDF points from the file's top-left. The series config still declares 42 physical pages in 23 production units.

| Property | Even page | Odd page |
|---|---|---|
| MediaBox and BleedBox | `[0, 0, 441, 666]` | `[0, 0, 441, 666]` |
| TrimBox | `[9, 9, 441, 657]` | `[0, 9, 432, 657]` |
| Safe box, measured 36 pt inside trim | `[45, 45, 405, 621]` | `[36, 45, 396, 621]` |

The spread seam is x = 441 pt. Essential elements are excluded from the protected x = 405–477 pt center band, except at the safe boundary itself. The 3,676 × 2,775 px synthetic raster splits at x = 1,838 px and reconstructs pixel-for-pixel when rejoined. Its per-page effective density is approximately 300.0816 × 300 PPI at 441 × 666 pt. The alternate synthetic 5 × 8 in no-bleed page exported at exactly 360 × 576 pt.

## Automated results

`python3 -B -m unittest discover -s tools/tests -v` ran **34 tests in 34.561 seconds. All 34 passed**, with zero failures, errors or skips. The full-bleed synthetic candidate independently revalidated at **100 PASS findings** with zero automated failures or warnings. The review report marks the applicable visual, independent and verification limits separately. Poppler confirmed two unencrypted 441 × 666 pt pages, the mirrored trim boxes, one embedded Unicode TrueType subset and two opaque 1,838 × 2,775 px raster placements at 300 PPI.

- Positive cases covered exact split and reconstruction, mirrored bleed and safe areas, embedded editable text and wrapping, vector controls, mirrored badge placement, actual-PDF previews, source and artifact hashes, and ordered preview assembly. The 5 × 8 in no-bleed fixture exercised a second printing geometry.
- Negative cases covered missing art, editorial blocks and fonts, unsupported glyphs, horizontal and vertical text overflow, gutter incursions, low PPI, malformed or unsupported geometry, wrong PDF dimensions, page count or order, encryption, duplicated pages, altered previews and changed source hashes. A preview assembled with omissions. Publishing was blocked for both an incomplete set and a complete 24-page synthetic set without review records.
- Security tests rejected path traversal, absolute and protected paths, symbolic-link path components, an existing output destination, duplicate YAML keys and Ruby object tags. Processing used offline project-relative inputs and new project-relative outputs under the existing workspace policy.

### Hybrid text edit

The edit replaced “The blue line crosses the fold.” with “The red line crosses the fold.” The new copy was extractable from the second PDF. Both composed page rasters, the source illustration SHA-256 and the layout SHA-256 matched the first render. The page 3 preview was byte-for-byte identical. The page 2 difference at 120 PPI was confined to pixel edges `[164, 239, 261, 258]` inside the changed text box. The two candidate and PDF hashes differed. An in-memory test authorization bound to the first candidate was rejected for the second with `assembly.review_identity`. No real review or approval record was created.

Generated evidence is under the ignored `tmp/assignment-05-verified/` path. The most useful files are `candidate/candidate.pdf`, `candidate/spread-guides.png`, `candidate/manifest.json`, `recheck/preflight.txt`, `recheck/preflight.json`, `changed-candidate/candidate.pdf`, `hybrid-comparison.json`, `assembled-preview.pdf` and `publish-rejection.json`. These can be regenerated with the documented commands. The Git checkpoint and separate original-source backup remain distinct from these reproducible outputs.

## Assignment 06 readiness

The technical engine is ready for the [pages 4–5 pilot](spreads/P04_P05/pilot.md) after the owner confirms the open production inputs. Its layout can represent the continuous hangar-to-launch background, timed countdown labels, four checklist rows, separate bubble text, writing lines, and mirrored star folios. The original blank star was inspected in place. It is an unchanged 180 × 165 px RGBA PNG, which fits a 43.2 × 39.6 pt placement at 300 PPI. Set the interior numeral box and optical offset during actual design and authorize component resampling if the compositing grid requires it.

Before rendering the real pilot:

1. Confirm the exact test copy and which crew and cargo interactions appear.
2. Select an authorized static TrueType candidate, record its license and version, and confirm the live typography and optically centered numerals at print scale.
3. Establish decorative panel and checklist, speech-bubble, countdown and writing-area coordinates on the authorized opaque art. Verify sufficient room for copy and interaction at the recorded type sizes. Resolve any need for artwork extension or a versioned derivative.
4. Identify the artwork provenance, exact book and spread requirements, page 3 and pages 6–7 references, actual PDF and preview bundle, and an authorized independent reviewer. Recheck unresolved science where the chosen text makes it applicable.
5. Keep the existing separate backup requirement open until backup completion is verified. Confirm the KDP marketplace and release metadata at the applicable stage.

The supported engine profile is English left-to-right portrait KDP.com preset paperback, full bleed or no bleed, with static TrueType type and RGB artwork. Creative fidelity still depends on artwork composition and type fit. Complex shaping, rich mixed-format runs inside a block, full PDF/X verification, arbitrary imported PDF clipping analysis and real KDP or physical proof verification were outside the synthetic test scope. Successful publishing assembly with genuine approval records was deliberately left for the release workflow. The tests exercise the preview path and publishing rejection gates. Actual pages 4–5, pilot illustrations and a final interior were outside this assignment.

## Final checkpoint audit

The original suite passed 34 of 34 tests. After fixes, the full suite passed 39 of 39 in 31.804 seconds with zero failures, errors or skips. The audit reran the documented CLI workflow using new synthetic inputs under ignored `tmp/assignment-05-checkpoint-audit/`. The candidate passed 100 automated preflight findings. PDF-only validation reported 67 passes and blocked production-input completeness as documented. Explicit preview assembly succeeded. Publishing rejected incomplete and unapproved interiors, a PDF with the wrong MediaBox even after its bundle hashes were recomputed, and a stale preflight disposition. Approval checks rejected stale candidate identities, mismatched PDF/page/review hashes, invalid dates, approval before review and unresolved warnings.

Engine I/O now uses no-follow directory and file descriptors and exclusive output creation. The synthetic fixture command uses the same output guard. The image decoder now accepts only supported raster formats to exclude delegate execution. The Ruby toolchain check and YAML parser share a fixed, shell-free execution path with Ruby startup hooks removed and relative or project-local executable search directories excluded. Publishing confirms the current disposition against the candidate manifest. Equivalent project-relative configuration paths normalize consistently.

All 84 provenance entries and 65 unique imported asset destinations matched their inventory checksums. Git showed changes only to the engine, test source and Assignment 05 documentation or status. Incoming files, generated proofs and fixtures, intermediates, caches and conventional project virtual environments remain ignored. The test sources are intentionally part of the untracked checkpoint candidate until the owner stages them. No original, approved copy, pilot page or review record changed.

The engine still assumes trusted installed dependencies and a trusted local repository. Candidate hashes provide integrity and record binding. The studio establishes reviewer identity and authority. The POSIX descriptor-based filesystem layer was exercised on the verified Intel macOS workstation. Full PDF/X conformance, subjective review, KDP acceptance and publishing with genuine reviews remain outside this audit.
