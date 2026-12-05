# Decision log

## Confirmed edition and production decisions

- Retain the approved [42-page sequence](story_plan.md). Our Solar System is the new pages 12–13 spread. Chapters after the insertion move two physical pages. The [approved 40-page structure](sources/original-documents/My_Imaginary_Space_Travel_Journal_Approved_40_Page_Structure.txt) remains source history.
- Use the established 6 × 9 in, Premium Color, full-bleed interior with a separate cover. Keep the 0.5 in safety distance from trim, title/body targets and US English audience settings. No additional pages or table of contents are authorized. [Edition configuration](book_config.yaml)
- Preserve page 3 for the astronaut, pages 4–5 for the panoramic design and the two supplied gold-star PNGs for numbering. The stuffed dog is optional. Regenerate all 23 units in the future system and retain original bytes as benchmarks. [Owner migration requirements](sources/assignment-02-text-retrieval.txt)
- The editable typography and artwork approach is an approved experiment for pages 4–5. The typography and panel treatment remain subject to the commercial-quality and review criteria. Evaluate the final workflow and whether to require a DOCX after the pilot. [Pilot](spreads/P04_P05/pilot.md)
- Assignment 04 routes verified exact duplicates to one repository path. Preserve the two ZIP wrappers and standalone file as supplied in ignored `incoming/`. On 2026-12-05, the owner approved ordinary Git for the current imported originals, with one byte-exact copy per unique asset, provenance and SHA-256 digests. Keep the raw packages backed up separately, leave Git LFS out of the current setup, and reassess as production artwork and revision history accumulate. [Import and provenance](sources/source_index.md)

## Assignment 07 owner feedback

- Approved permanently for this book: the [safe-area composition requirements](book_bible/style_guide.md#safe-area-composition), with the established 0.5 in from trim and additional visual clearance for essential content. The recovered pages 4–5 remain the commercial illustration benchmark.
- Required for Assignment 08: the [clean and technical pilot comparisons](spreads/P04_P05/pilot.md#mandatory-pilot-comparison-package) using exact originals and actual candidate PDF previews. Evaluate applicability beyond this pilot in Assignment 09.
- Pending: exact copy and interaction scope, provisional typography and folio treatment, mapped composition and artwork generation authorization. Confirm the neighboring references and independent reviewer for the actual handoff.

## Assignment 08 first-candidate authorization

The owner approved the Assignment 07 editorial content and activities, the continuous hangar-to-launch composition, the original-quality illustration direction, the proposed provisional typography and the original gold stars with editable numerals. This approval authorizes artwork generation and production of the first visual candidate and both comparison PDFs. Use manual import if local delivery fails. The pilot type decision remains provisional. The requested stopping point is owner visual feedback on the candidate and comparisons. Independent review, exact candidate approval and Git staging, commit or push are outside this run.

## Assignment 08 revision 02 owner direction

The owner declined v01 because the regenerated pages lost checklist illustrations, the typography looked conventional and the countdown cards looked unfinished. The [revision inventory](spreads/P04_P05/requirements.md#revision-02-visual-component-inventory) records the required original decorative features, the scope of the typography experiment and the composition corrections. Keep the approved editorial copy and two crew and cargo prompts. Present [revision 02](spreads/P04_P05/versions/v02/handover.md) for visual feedback before independent review.

## Revision 03 owner direction

The owner accepted the revision 02 page 4 art direction and requested an unsplit “Communications” label and better folio placement. Page 5 returns to the three original imaginative launch instructions with the new Earth-orbit conclusion. Preserve page 4's artwork and review the [lightweight revision 03 comparisons](spreads/P04_P05/versions/v03/handover.md) before further production.

Adopt the studio's configurable draft, detailed review and final print modes. Preserve original native files and separate review derivatives. Use final print only after creative approval and require explicit print-quality provenance for publishing. Selective hybrid decisions for this spread are documented in the handover.

## Reconciliation and proposed resolutions

| Issue and scope | Evidence | Resolution or decision needed |
|---|---|---|
| 40 versus 42 pages, plus historical TOC and final blank discussion | Original master and earlier approved structure versus owner Assignments 02 and 04 | 42 pages is explicit. Preserve the historical map; use pages 12–13 for the bridge and 42 as the single certificate. Check book block and previewer pagination at assembly. Additional pages and TOC require approval. |
| Heading variants and numbering, 03–15 | Reference art reads “Meet Your Mission!” and uses “Launch Countdown!” and “Earth From Above” as page-specific titles. The Mercury discussion says “Mercury”; the two owner maps use “Mercury – The Swift Planet.” Solar art unavailable. | Preserve structural titles and verbatim visible lettering in their own evidence fields. Retain the active Mercury and Solar labels. Confirm displayed wording when any missing proof returns or the relevant unit enters editorial review. |
| Editable type and review package | The original master prefers separate type and permits embedded lettering after inspection; the original reusable prompt asks for integrated design, PNGs, a two-page PDF, DOCX and marked previews. The owner later approved a hybrid pilot and deferred the DOCX decision. | Preserve integrated panel design and test separately editable copy. The pilot can use a two-page PDF with one physical page per PDF page, paired proof and review evidence. Decide whether per-page PDFs or DOCX become required packaged outputs after the pilot. |
| Pages 4–5 crew/cargo and exact wording | The master scope and original logbook include crew/cargo writing and detailed training/countdown. The approved visual benchmark shows cargo and an optional dog, a short checklist and a simpler countdown, without crew/cargo fields. Specific written copy approval remains unverified. | Use the visually transcribed wording as a proposed fidelity baseline. Owner confirms its use in the pilot and whether to demonstrate crew/cargo interaction in copy or keep crew/cargo visually represented in this test. Any enrichment needs supplied and approved wording. |
| Legacy design approval versus print safety, pages 3–7 | Page 3 and 4–5 are designated references. The 6–7 recovery reports historical owner approval unlinked to a digest. Raster inspection found unsafe placement and resolution limits. | Retain approved visual roles and capture the documented deficiencies as tests for the new pipeline. Review and approve exact future renditions using the studio process. [Legacy inspection](sources/legacy_asset_report.md) |
| Fold margin and legacy image treatment | The original master mandates a 0.5 in setback and the migration specifies 1 in across the fold. The guides and flattened artwork show content crossing those bounds. Solar margin fading and Mercury background concerns are reported with no proof available. | Derive the guard bands from fixed trim geometry. Verify complete badges, title, activities and other essential content. Inspect background rollover, edge continuity and stretch. Leave Solar layout and Mercury art findings open until their unit work. |
| Scientific wording and source adaptations | “0 gravity (Zero Gravity)” on p6 versus the logbook free-fall explanation. Other flags include solar viewing, moon phase and rotation periods, changing moon counts and source claims listed in the units. The logbook calls its cover “OFFICIAL NASA-STYLE” and offers sketch/passport activities. | Preserve source and visible wording. Flag and later fact-check with authoritative references, agree corrections and where to retain activity content. No scientific copy was changed or approved in Assignment 04. |
| Physical spine and text | A historical cover/spine proposal was mentioned. No cover is in the handoff. The studio threshold is 80 pages. | At 42 pages a physical wrap spine exists. Use the actual cover template at release without printed spine lettering. Cover metadata waits for cover production. |
| Binary portability | Imported member limits are compatible with ordinary Git CLI. The latest ZIP wrapper crosses GitHub’s ordinary file limit. Git LFS was previously unavailable. | The owner approved the [storage strategy](sources/storage_strategy.md) during Assignment 04 finalization. Reassess storage as production assets and revisions accumulate. |

## Decisions by stage

- **Before a fidelity pilot run** — Confirm the copy baseline and verify the planned interaction scope for pages 4–5. Record a licensed font candidate and version during design so the typography test is reproducible. Authorize the reviewer and define the version-specific handoff before review. The handoff can use an approved separate context or a qualified independent human reviewer.
- **At the relevant editorial stage** — Confirm unresolved headings or exact copy, scientific changes and how to adapt sketch/passport activities. Set front- and back-matter folios, ISBN and copyright year when those pages enter production.
- **After the pilot or before release as applicable** — Decide final type, palette specifications if useful, implementation and DOCX policy based on pilot results. Confirm actual KDP marketplace and publication metadata before release. Validate the processed page count and cover template at assembly.

## Assignments 09–10 — Setup and creative approval scope

The owner directed completion of the full setup before further page-by-page creative review. The [pages 4–5 v03 draft](spreads/P04_P05/versions/v03/creative-draft/candidate.pdf) remains unapproved and available for its separate unit session. The accepted v02 page 4 visual direction and the authorized pilot wording retain their recorded scope.

Apply selective hybrid production per unit. Preserve illustrated panels, icons and display lettering where justified, keep functional text and controls editable where practical, and record the actual layers and exceptions. Use lightweight actual-PDF comparisons for creative review. Final print validation, independent review and exact-candidate owner approval remain separate. The proposals in the 23 production briefs are pending unless the underlying decision record expressly approves them. Book-wide typography and the path to genuine print-native detail remain open.

## Assignment 11 recovered owner direction

The 42-page order remains active. Assignment 11 confirms the master page 3 likeness, natural bleed without bands or deformation, and complete essential elements within the applicable safety areas. The 15% panoramic zone is recovered creative guidance for new work on the recovered panoramas, with broader scope awaiting confirmation. The Sun portrait and Venus pairing decisions remain open. The approved visual direction for the curved asteroid belt is preserved. Historical proofs and the latest corrected, unapproved Venus illustration enter the studio as references. See the [source decision evidence](sources/incremental-recovery/MASTER_UPDATES/new_decisions.md) and [handover](assignment_11_handover.md).
