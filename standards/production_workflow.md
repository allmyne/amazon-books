# Production and independent review workflow

The repository is the source of requirements. Start with [AGENTS.md](../AGENTS.md), then load the relevant workflow and the applicable edition and unit. [Studio rules](studio_rules.md), [quality standards](quality_standards.md), [KDP rules](amazon_kdp_rules.md) and [review policy](review_policy.md) govern decisions. The [offline engine](../tools/README.md) performs deterministic work.

## Everyday use

| Task | Prompt for the current Work environment |
|---|---|
| Produce | Read `workflows/skills/produce-spread/SKILL.md`. Produce pages 4–5 of My Imaginary Space Travel Journal once its required inputs are approved. |
| Review a candidate | In a fresh session with this checkout, read `workflows/skills/review-spread/SKILL.md`. Independently review handoff `<repository-relative handoff.json>` for candidate `<full ID>`. |
| Correct findings | Read `workflows/skills/produce-spread/SKILL.md`. Correct the failed findings in `<review report>` for candidate `<full ID>`. Prepare a new candidate and handoff. |
| Owner approval | I approve candidate `<full ID>` with PDF SHA-256 `<digest>` and independent review `<path and digest>`. Record that decision against those exact files. If warnings remain, the owner also states which warning IDs they accept and why. |
| Review the assembled book | In a fresh session, read `workflows/skills/review-book/SKILL.md`. Review the complete `<book>` for publishing readiness using `<assembly spec and export>`. |

The three repository-based skills live in [workflows/skills](../workflows/skills/). Read the chosen file by its path. This is the supported invocation in this checkout. See the [platform findings](production_workflow_capabilities.md) before relying on native discovery or delegation on another laptop.

## Candidate handoff

The producer selects the authorized edition and source snapshots, renders with the engine and checks its disposition. The handoff augments the existing candidate manifest with the contextual review inputs. It does not duplicate manifest ownership, embed binary files or store a producer quality verdict. Use stable repository-relative paths. Point to immutable requirement and reference revisions where practical and retain exact bytes under [studio storage rules](studio_rules.md).

Write a JSON request using this shape. These paths illustrate a future assignment. Keep the mutable production tracker out of the evidence list. Its state should reference the handoff and reports.

```json
{
  "assignment": "08",
  "book": "example-book",
  "unit": "P04_P05",
  "producer": "Producer session or identity",
  "synthetic": false,
  "candidate": "books/example-book/build/p04-p05-v01",
  "config": "books/example-book/book_config.yaml",
  "book_layout": "books/example-book/book_bible/layout_rules.yaml",
  "typography": "books/example-book/book_bible/typography.yaml",
  "book_requirements": ["books/example-book/book_bible/style_guide.md"],
  "unit_requirements": ["books/example-book/spreads/P04_P05/requirements.md"],
  "source_content": ["books/example-book/spreads/P04_P05/content.md"],
  "visual_references": ["books/example-book/reference.png"],
  "adjacent_pages": ["books/example-book/approved/p03.pdf"],
  "unresolved": [],
  "review_output": "books/example-book/spreads/P04_P05/reviews/v01-review.json"
}
```

Omit `book_layout` or `typography` only if they were inapplicable at render. Supply every applicable book and unit requirement, reference and adjacent revision. For genuinely inapplicable visual or adjacent evidence, use an object containing a nonempty `not_applicable` reason. Missing applicable evidence blocks progression. Record unresolved questions and their scope. An unresolved mandatory decision blocks the affected stage even if technical checks pass.

```sh
python3 -B -m tools.book_engine prepare-handoff "$request" --output "$handoff"
python3 -B -m tools.book_engine verify-handoff "$handoff"
```

Run from the verified checkout. Use new paths with existing parent directories. The handoff includes edition and candidate IDs, ordered pages, PDF and preview paths/hashes, preflight report and candidate/configuration/context dependencies. Both commands rerun technical PDF checks, replay the previews independently from the supplied PDF using the existing renderer and compare their hashes. A preview mismatch on a different laptop blocks review until the recorded compatible renderer can be used or a fresh candidate is prepared. `PASS` from these commands is a mechanical check. The packet preserves independent review as pending.

## Independent handoff

Provide a separate reviewer with the verified checkout, handoff path and expected full candidate ID. A delegated fresh context uses only that structured task and project files, never producer conversation history. A manual Work or Codex session uses the review prompt above. The owner can also appoint a qualified independent reviewer under studio policy. Use project-relative paths and supply the same exact artifacts through authorized project storage if the reviewer uses a different laptop. A fresh reviewer verifies the handoff independently and views the actual PDF-derived images.

The reviewer records its context and reports only to the specified review path or returns the report for authorized placement. Shared workspace access makes that a workflow restriction unless the host independently provides a read-only role. If restricted roles are required and unavailable, arrange the manual handoff under the appropriate permissions. Self-checks remain production evidence.

## Review and approval records

The review JSON is the full report. Use the existing engine fields `candidate_id`, `pdf_sha256`, `pages` (physical indices), `status`, `name`, `date` (ISO date) and `independent: true` only for an actual independent review. Add `book`, `unit`, `review_context` (session or equivalent independence evidence), `handoff` (relative path), `handoff_sha256` (exact file digest) and `findings`. Each finding is an object with `category` (`technical`, `editorial`, `visual` or `continuity`), `status`, `rule`, `location`, `observed`, `expected` and `correction`. Include all categories and every applicable unresolved finding. PASS findings can record that no correction is needed. The review binds applicable rule, reference and neighbor versions through the handoff.

After an explicit owner decision, preserve the decision evidence and write a separate owner record with the engine fields `candidate_id`, `pdf_sha256`, `pages`, `name`, `date`, `status: "APPROVED"` and `review_record_sha256`. Compute the review digest as specified by [the engine](../tools/README.md#validation-review-and-release). Warnings require explicit `accepts_warnings: true` and a nonempty `warning_resolution`. Add the review and approval paths to the ordered assembly specification. Publishing checks both records, current technical results and handoff evidence, and regenerates the bound previews from the same PDF. The recorded producer, reviewer and owner names must be distinct. Synthetic packets are mechanically excluded from publishing. The engine cannot authenticate a person, prove actual independence or determine whether the handoff selection covered every applicable rule. The studio verifies authority, role separation and scope. JSON is locally editable.

## Lifecycle and correction

Use the existing tracker and exact candidate evidence. Advance only when the supporting artifact or decision exists.

| Current stage | Next action and evidence |
|---|---|
| Not started | Load inputs. Enter BLOCKED if mandatory inputs conflict or are missing. Resolve the specific blocker before resuming the affected step. |
| Candidate created | Record its ID and technical disposition. For FAIL or BLOCKED, keep evidence and correct or resolve before preparing a handoff. PASS or WARNING can advance to awaiting independent review. |
| Awaiting independent review | Deliver the verified handoff. Review FAIL goes to correction, BLOCKED awaits evidence. PASS or WARNING goes to awaiting human approval. |
| Awaiting human approval | Verify distinct reviewer and owner authority and exact review binding. Approve only on explicit owner authorization and disposition of open warnings. A declined decision goes back to correction or stays pending as directed. |
| Approved | Keep the exact approved outputs and history. Material edits require a fresh candidate, technical validation, independent review and owner decision. Record supersession and the successor ID when applicable. Retain the old evidence and remove stale approvals from active use. |

For changes in applicable requirements or references, assess affected units and record the reason. The gate requires current dependency bytes. If a changed dependency has no material impact, obtain a documented reviewer reaffirmation against the fresh handoff and bind the owner's decision to that report. A material change requires renewed substantive review and revalidation of the affected scope.

The proposed operational default is at most two correction attempts in an autonomous cycle. The owner may authorize more. Keep reviews and candidates versioned, correct only affected material where feasible, and prefer text or layout edits over artwork regeneration. Escalate any remaining issue with the implicated rule, evidence and decision needed.

## Portability

Use the same authorized repository files, exact artifact revisions, licensed fonts and compatible local engine dependencies. Check the physical checkout, run the engine environment command and synthetic tests on a different laptop, and verify hashes after moving files. The [engine guide](../tools/README.md) records its supported profiles. Avoid loading unrelated books or high-resolution art when the relevant actual preview plus source inventory provides sufficient evidence. Inspect originals when needed to resolve a visual question.

## Quality modes

The engine reads [the studio quality settings](production_quality.json). The draft and detailed-review PPI are downsampling caps and comparison targets. Work below them retains its existing pixel count. Compression affects review raster content only, with live text and vector controls retained in the candidate PDF. Comparison sheets use matching page proportions and display scales. They use compressed raster previews of both versions, with vector annotations and technical guides.

| Mode | Default settings | Use |
|---|---|---|
| Draft | 120 PPI and JPEG quality 85. Comparison target 1–3 MB. | Creative development and routine revisions. |
| Detailed review | 180 PPI and JPEG quality 93. Comparison target 3–8 MB. | Closer visual inspection if needed. |
| Final print | Native-quality raster retained. Apply the edition and KDP minimum density and geometry. | After creative approval, with complete technical validation and independent review. |

Comparison sizes are configurable targets, and native detail is recorded separately from working and embedded raster pixels. The manifest and PDF metadata identify the mode. Publishing assembly requires an explicit final-print bundle and reruns the print checks. Historical unclassified bundles remain available for visual comparison and require a verified final-print rerender for publication.

In hybrid work, inventory illustration, fixed display lettering, live wording, independently rendered controls and reusable visuals. Resolve changes in the relevant layer and record visual checks for baked-in type. Preserve the original creative asset and previous candidates.

## Creative review

Before generation, inventory essential artwork, optional ornament, integrated display type, editable reading copy, interactive elements and reusable graphical components. Plan panels around the established safe areas, fold and space needed for child handwriting. Embedded display copy requires exact recorded text and a reading-scale visual and safety check. Use local edits for live text, layout and separate components when they achieve the requested result. If one page is accepted, keep its art and accepted wording wherever possible and test any change at the seam in the complete spread. Resolve fit by recomposing the affected elements and preserve type size, proportions and full bleed.

During creative development, present a draft and its clean and technical package before investing in final print processing. Use original-versus-candidate views for recovered historical art. For a spread, present each page plus the full panorama or the paired page view when the historical continuous artwork is unavailable. Use clean candidate and technical candidate views when no matching historical artwork is available. Label any unregistered reference and use the exact PDF-derived previews, trim, safe-area rectangles, and gutter guides. Use the [local comparison command](../tools/README.md#creative-review-packages). Include a concise, candidate-specific assessment of changes and outstanding problems. Creative feedback can span multiple drafts. Record what the owner accepts and the scope of any requested revision.

AI image-generation settings determine the supplied artwork. Local PDF quality settings affect only the review derivative or print placement. Record native dimensions and effective native PPI, working/resampled pixels, embedded raster density, and what remains uncertain. Increasing pixel count adds no native detail. Resolve genuine print detail during authorized print production and obtain owner authorization for any change to accepted artwork.

A creative package is producer evidence. The final-print candidate still needs the exact [independent handoff](#independent-handoff), current technical checks and explicit owner approval.

## Storage and housekeeping

1. Save native generated and supplied artwork at its highest available source resolution. Record its canonical path, SHA-256, provenance and rights evidence before clearing any delivery copy. Verify that neither an exact manifest nor a review still needs the delivery path.
2. Default to the studio draft profile for creative review. Generate lightweight comparison PDFs and PDF-derived previews on demand. Put reproducible working rasters, comparisons and synthetic outputs in scoped ignored build or temporary directories. Remove those temporary outputs once their purpose is complete and dependency checks pass.
3. Preserve exact meaningful candidates, editorial and creative decisions, candidate manifests, review records, and owner approvals together. Treat every manifest-bound artifact and source path as a dependency. Record supersession and hashes when retiring a derivative and update ordinary links. Keep historical records immutable.
4. After material updates to the tracker or briefs, refresh the dashboard and check its links. Before each Git checkpoint, verify protected assets and the regression suite, inspect tracked, untracked and ignored paths, and estimate new binary payload and Git storage growth. Track essential sources and meaningful history. Keep temporary outputs out of the checkpoint.
5. Keep original transfer packages pending verified backups. Monitor the largest binaries and cumulative Git object growth. Reassess storage and Git LFS when repeated new artwork versions materially affect clone size or maintenance.

## Dashboard updates

Use the canonical dashboard as the entry point for unit production. After artwork generation or import, candidate revision, recorded creative feedback, approval change, a brief or prompt edit, or unit completion, the producer or maintainer records the applicable update in the authoritative production tracker and unit files. The tracker links imported history and records any featured artwork, draft, approval evidence, corrections and resume prompt. Keep exact artistic approval and final print approval separate. The independent reviewer still writes to the designated review destination; the producer or maintainer records the status and refreshes the dashboard after receiving the review.

From the verified repository root, regenerate the book’s canonical HTML and run `python3 -B -m tools.book_engine.dashboard BOOK --check` before handover. This compares the saved HTML against the current tracker, prompts, briefs and source inventories, using the saved timestamp. Include the same canonical HTML in any checkpoint that changes the dashboard inputs. The HTML includes formatted records and review-sized visual derivatives for the Work preview. Keep source records and original images and PDFs in the repository. When handing over a change in Work, point the owner to the current workspace file and the updated regeneration timestamp.

### Persisting a material revision

Save a new version's highest available native artwork and editable text where available. Record the current editorial copy, layout inputs, consolidated illustration prompt, exact generation or editing instructions when accessible, and owner feedback, including accepted and rejected decisions. Label any reconstructed prompt guidance. Keep earlier meaningful versions and approved artifacts intact. Update the brief when the unit's working requirements or decisions change.

Record the newest revision identifier, the actual material-update date and a short description in the tracker. Link the current editorial record and consolidated prompt when they have version-specific paths. Link the applicable feedback, revision history, technical review and final approval records as evidence becomes available. Register current art and draft paths in their respective fields. Update corrections and approval state only from documented evidence.

A production change is complete once the saved records and canonical dashboard agree. Run regeneration and the freshness check, then verify the changed unit shows the right revision, thumbnail, copy or record links, and statuses. If synchronization fails, retain the saved revision, report the failure as incomplete, and correct it before presenting the change as complete.
