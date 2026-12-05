# Pages 4–5 pilot — Mission Preparation & Launch

Test the production engine with a continuous illustrated spread, integrated decorative panels and separately editable lettering and interaction controls. Preserve the book’s visual quality and the physical dimensions. This specification records inputs and acceptance checks. Development, new artwork and rendering follow in later assignments.

## Definitive input inventory

| Purpose | Exact input |
|---|---|
| Character identity and preceding page | [Original page 3 artwork](../../book_bible/references/character/Meet_Your_Mission_Page03_KDP_Refined_artwork.png), [page 3 requirements](../P03/requirements.md) |
| Main composition, lighting and panel treatment | [Original pages 4–5 panorama](../../book_bible/references/panoramic-design/Pages_04-05_Panoramic_Master_SafeLayout_Review.png) |
| Legacy print appearance and split comparison | [Original two-page review PDF](references/legacy-pdfs/Pages_04-05_SafeLayout_Review.pdf), [left PNG](references/artwork/Page_04_SafeLayout_Review_300dpi.png), [right PNG](references/artwork/Page_05_SafeLayout_Review_300dpi.png) |
| Historical composition review and guide methodology | [Review DOCX](reviews/historical/Pages_04-05_SafeLayout_Review.docx), [left guide](reviews/historical/Page_04_SafeMargin_Guide.png), [right guide](reviews/historical/Page_05_SafeMargin_Guide.png), [measured hazards](../../sources/legacy_asset_report.md#geometry-and-observed-issues) |
| Number badge source | [Blank PNG](../../book_bible/references/page-number/Page_Number_Badge_Blank_Master.png) and [numbered reference](../../book_bible/references/page-number/Page_Number_Badge_Reference_03.png) |
| Next page and transition | [Legacy pages 6–7 PDF](../P06_P07/references/legacy-pdfs/06.Pages_06-07_KDP_Final.pdf), [orbit spread requirements](../P06_P07/requirements.md) |
| Copy, interactions and historical basis | [Transcription and original source links](content.md), [unit scope](requirements.md), [illustration directions and historical prompt link](illustration_prompt.md) |
| Edition and geometry | [Edition](../../book_config.yaml), [layout rules](../../book_bible/layout_rules.yaml), [type targets](../../book_bible/typography.yaml), [KDP checks](../../../../standards/amazon_kdp_checks.yaml) |
| Commercial quality and sign-off | [Book style](../../book_bible/style_guide.md), [studio quality](../../../../standards/quality_standards.md), [independent review](../../../../standards/review_policy.md) |
| Source integrity | [Member SHA-256 and provenance](../../sources/asset_inventory.csv) |

## Acceptance checks

| Test | Evidence |
|---|---|
| Panorama | One undistorted panorama with a coherent transition from hangar to launch. Compare a paired preview and both pages. Record the precise split and inspect a central-band zoom. |
| Character and commercial quality | Compare the render with page 3 and the original panorama. Check likeness, suit, lighting, scene depth, panel integration, legibility, visual hierarchy and transition to orbit. |
| Editable typography | Store and inspect the editable titles, ordinary body copy, speech bubble lettering, countdown, interaction components and any writing lines. Compare each string to the accepted baseline. Check the 14 pt and 22–26 pt targets, font version, licensing, glyph fit and embedding. |
| Checklist and controls | Left-page panel with four item checkboxes and legible labels/icons. Correct order and spacing. Keep all essential panel content in the protected area; maintain readable countdown cards on the right. |
| Folios and protection | Place editable 4 and 5 on the shared approximately 0.60 in star. Check both complete badge silhouettes, essential artwork, all titles and text against the mirrored safe rectangles and 72 pt center exclusion. Use the current geometry and the historic guides as comparison evidence. |
| Print geometry and raster | Export two physical portrait PDF pages at exactly 441 × 666 pt. Check side-specific bleed, crop and center behavior, edge artifacts, image placement and embedded type. Record native raster dimensions and effective PPI of placed assets, plus any resampling. |
| Text-only change | Change a sample string in editable type and re-export. Compare SHA-256 of the master background and compare images away from the amended type area. Record panel fit, unchanged art source and new version identifiers. |
| Independent evidence and approval | Supply the exact candidate inputs, outputs, neighboring references, technical evidence and [comparison package](#mandatory-pilot-comparison-package) to a separate reviewer. Obtain and document the independent report and separate owner decision. |

## Mandatory pilot comparison package

Once there is a real Assignment 08 candidate, prepare two landscape review PDFs with deterministic local tools. Each uses the following three comparison sheets. Keep the recovered original on the left and the exact regenerated candidate on the right.

| Sheet | Original source | Regenerated source |
|---|---|---|
| Page 4 | Exact page 4 split PNG from the input inventory | Page 4 preview derived from the exact candidate PDF |
| Page 5 | Exact page 5 split PNG from the input inventory | Page 5 preview derived from the exact candidate PDF |
| Pages 4–5 | Exact recovered panoramic PNG from the input inventory | Joined spread preview derived from both pages of the same candidate PDF, in left-to-right order |

Match a single physical display scale, full published page proportions, side orientation and outside-bleed treatment for both columns. Show the complete images without cropping, stretching or replacing any portion. Identify the original asset and candidate version on each sheet. Include the candidate ID and PDF SHA-256 with the package.

- **Clean comparison.** Use both images without overlays to assess commercial quality and visual fidelity.
- **Technical comparison.** Apply blue trim lines, red safe-area rectangles and the same center-gutter band and seam markings to each column using the [book geometry](../../book_bible/layout_rules.yaml). On individual pages, show that page's half of the exclusion band at its binding edge. Use review-only overlays with the same placement and style on both versions.
- **Assessment.** Include a concise, version-specific assessment of visual quality, character consistency, typography, composition, margin improvements, intentional content changes and remaining problems. Cite the applicable page or region. The independent reviewer verifies the inputs and assesses the evidence separately.

Use the [reusable local comparison builder](../../../../tools/README.md#creative-review-packages) from the verified checkout with the [pilot originals mapping](references/visual-review.json). For an exact replay of the preserved v03 draft, use the [archived candidate command](versions/v03/handover.md#portable-creative-review).

The assessment JSON contains the exact `candidate_id` and one concise text finding for each of `visual_quality`, `character_consistency`, `typography`, `composition`, `margin_improvements`, `intentional_content_changes` and `remaining_problems`. Use a new output directory. The builder checks the recorded PDF-derived previews against a fresh replay and verifies the recovered asset hashes against the source inventory. Bind both PDFs and the assessment JSON in the handoff's visual evidence, alongside the exact originals and standard candidate evidence. Rebuild and rebind for every revised candidate sent for approval. The comparisons supplement automated preflight and independent visual review. The pilot package is required for this unit. The reusable studio workflow carries these deliverables into later units as applicable.

## Original pilot readiness baseline

Before the pilot, the definitive reference inputs and print acceptance tests are ready for engine design. Before running the pilot with new artwork, confirm the visible copy as the test baseline and settle the crew/cargo interaction scope. Select and record a licensed font candidate as part of pilot design. Establish an authorized independent reviewer and exact-render handoff before the review stage. The choice of final typography, production format and any DOCX package can follow the pilot. At that checkpoint, candidate production and independent review were pending. See the [current unit brief](production-brief.md) for the next creative session.

## Assignment 07 entry checklist

Use this checklist to prepare the pilot and record the creative decisions in Assignment 07. Produce and independently review the candidate in Assignment 08.

Use the [producer and reviewer workflow](../../../../standards/production_workflow.md) and bind the actual unit handoff to the inputs above. Record exact versions and clarify the status of recovered neighboring benchmarks. An applicable approved neighbor that is missing or unresolved blocks the affected review.

- [ ] Approve the exact editorial baseline for each side, including checklist wording, countdown order, bubble text, launch message and prompts. Resolve the Earth-orbit versus escape-speed framing and vehicle-specific countdown if the adopted text introduces those claims.
- [ ] Decide whether crew and cargo appear as artwork, checklist content or writing prompts, and specify any launch-sensation response. The legacy panorama and logbook differ on this scope.
- [ ] Select the candidate static TrueType family and weights. Record exact files, versions, license and embedding evidence. Confirm print-scale fit, star numeral placement and folio treatment.
- [ ] Approve panel geometry for the checklist, speech bubble, countdown cards and any writing area. Record the seam, safe rectangles, usable interaction area, and the star's editable numeral box and optical offset.
- [ ] Authorize the artwork route and any crop, extension or versioned derivative. Confirm the exact approved benchmark and character revisions, neighboring references and source/provenance record. If generation is authorized, confirm how the exact original bytes will enter the checkout.
- [ ] Before review, appoint a genuinely separate reviewer, verify their access to the exact handoff, and retain the independent and owner records separately.

## Assignment 07 proposal and handover

The [visual owner decision package](reviews/assignment-07/owner-decision-package.pdf) and [production brief](reviews/assignment-07/production-brief.md) were reviewed by the owner. The [approved safe-area composition requirements](../../book_bible/style_guide.md#safe-area-composition) and [comparison deliverables](#mandatory-pilot-comparison-package) now apply. The [proposed exact copy](reviews/assignment-07/proposed-copy.json), [layout plan](reviews/assignment-07/proposed-layout.json) and [art prompt](reviews/assignment-07/proposed-illustration-prompt.md) were the inputs for the pilot authorization recorded in the [book decisions](../../decisions.md). The existing checklist records the approval gates. The local engine accepted the proposed placements during an in-memory planning check. Assignment 08 begins with authorization and artwork delivery. Candidate production, exact-render handoff, independent review and candidate approval remain pending.
