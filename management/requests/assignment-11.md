# ASSIGNMENT 11 — Incremental Creative Recovery & Import

## 1. Objective

Assignments 01–10 and final repository housekeeping are complete.

The owner has recovered additional creative assets, historical prompts, editorial content, revision instructions and design decisions from the original Space Travel Journal conversation.

All 13 ZIP packages have been downloaded into:

`incoming/incremental_export/`

The reported export contains 218 archive entries totaling approximately 529 MB before splitting.

Import and reconcile these materials into the existing publishing studio.

This is a content synchronization assignment, not a new infrastructure development assignment.

## 2. Workspace security

Follow root AGENTS.md and all existing workspace security, provenance, storage and local-tool efficiency policies.

Verify the physical working directory before accessing files.

Use deterministic local tools wherever possible.

Do not access files outside the authorized workspace.

Do not install additional software.

## 3. Verify and inventory incoming packages

Locate all 13 incremental export packages.

Before extraction:

- Verify ZIP integrity.
- Calculate archive SHA-256 checksums.
- Inspect archive member paths for unsafe extraction destinations.
- Identify conflicting or overlapping archive entries.
- Verify completeness against the supplied inventory and manifests.

Extract into a temporary workspace-local staging directory.

Preserve original filenames, bytes and provenance.

Verify the supplied asset checksums.

Report missing packages, checksum mismatches or incomplete records.

Do not silently overwrite conflicting files.

## 4. Deduplicate against the existing repository

Compare recovered files against existing source materials, references, artwork and production candidates using SHA-256.

Distinguish:

- Exact duplicates already preserved.
- Newly recovered original artwork.
- Previously missing historical artwork.
- Intermediate illustrations.
- Historical PDF proofs.
- Margin guides and technical review documents.
- Master character references.
- New creative instructions.
- Original historical prompts.
- Reconstructed prompt guidance.

Do not assume similar-looking images are duplicates.

Do not remove or overwrite existing original assets.

Reuse canonical existing files where possible while preserving the original provenance and filename associations.

## 5. Reconcile recovered production units

Pay particular attention to:

- P08_P09 — The Sun.
- P10_P11 — Exploring the Moon.
- P12_P13 — Our Solar System.
- P14_P15 — Mercury.
- P16_P17 — Venus.
- Any additional earlier materials included in the export.

For every affected unit, inspect its existing production brief, recovered documentation and relevant artwork.

Update the appropriate existing files, including:

- requirements.md
- content.md
- illustration_prompt.md
- layout.json, where supported by actual evidence
- Reference inventories
- Revision history
- Owner decision records
- Individual startup prompt
- Production status

Do not invent exact layout coordinates or approval evidence.

Preserve existing information that remains valid.

## 6. Historical prompt recovery and integration

This is a critical part of the assignment.

Recover and preserve every available:

- Original illustration generation prompt.
- Original image editing prompt.
- Owner correction instruction.
- Creative feedback message.
- Rejected design instruction.
- Accepted visual direction.
- Editorial instruction.
- Technical correction instruction.

Preserve exact historical wording wherever available.

Clearly distinguish:

A. Exact original prompts.

B. Exact owner instructions.

C. Reconstructed historical prompt guidance.

D. Newly consolidated production instructions.

Do not represent reconstructed prompts as verbatim originals.

For each affected production unit, integrate applicable recovered instructions into its current illustration prompt and production brief.

The consolidated production prompt must contain the useful creative knowledge needed to resume the page without reading the original conversation.

It must incorporate:

- The intended composition.
- Character appearance and consistency.
- Educational content.
- Illustration style.
- Accepted visual elements.
- Rejected visual elements.
- Previous mistakes to avoid.
- Applicable layout and margin requirements.
- Relevant artwork references.
- Outstanding owner decisions.

Retain historical prompts separately for provenance and future reference.

Do not merely copy historical prompt documents into an archive without updating the active production instructions.

## 7. Reconcile master requirements

Review the recovered MASTER_UPDATES documentation against the existing Book Bible and studio standards.

Pay particular attention to:

- Actual page 3 artwork as the master character reference.
- Consistent facial features, hairstyle, apparent age, costume and emblems.
- Natural full-bleed illustration backgrounds.
- Prohibition of artificial borders, blurred margins, mirrored extensions and image distortion.
- Central 15% protection in panoramic compositions.
- Complete information panels inside the applicable safe area.
- Titles, labels and complete page-number stars inside the safe area.
- Native versus interpolated image resolution.
- Separation of artistic approval from technical publication approval.
- The revised 42-page structure.

Distinguish between mandatory KDP requirements and stricter owner-defined creative or layout requirements.

Where a recovered requirement is compatible with existing rules, integrate it.

Where requirements conflict or their intended interpretation is uncertain, document the conflict and request an owner decision.

Do not silently weaken existing safety margins.

Do not silently convert a stricter owner requirement into a less restrictive one.

## 8. Inspect and classify recovered artwork

Use the available historical evidence to associate recovered artwork with the correct page and revision.

Where practical, create lightweight visual contact sheets for affected production units.

Contact sheets should identify:

- Artwork filename.
- Historical revision or sequence, where established.
- Native pixel dimensions.
- Creative approval status.
- Technical approval status.
- Known corrections.
- Provenance.

Use lightweight review formats consistent with the final housekeeping policy.

Do not generate oversized comparison PDFs.

Do not infer chronological order solely from filenames.

Mark uncertain associations explicitly.

## 9. Special attention — Pages 16–17

The recovered export identifies:

`a_vibrant_polished_highly_detailed_cartoon_educa.png`

as the latest page 16 illustration generated after the owner requested correction of the boy using the master character reference.

Verify this association against the supplied evidence.

Preserve the illustration at its original native resolution.

Do not mark it as approved.

Do not associate previously generated Venus PDFs with this latest corrected illustration.

Preserve the historical instructions concerning:

- The boy inside the spacecraft.
- The boy looking through the window.
- The visible planets.
- The boy pointing toward Venus.
- Venus maintaining its intended relative size.
- Character consistency with page 3.
- Rejection of artificial edge bands.

Page 17 artwork and a PDF corresponding to the latest corrected page 16 were reportedly not recovered.

Verify and document these limitations.

Do not generate replacement artwork during this assignment.

## 10. Approval and provenance

Preserve the distinction between:

- Historical artwork.
- Rejected artwork.
- Preferred creative direction.
- Explicit artistic approval.
- Current production candidate.
- Independent technical review.
- Final owner approval.
- Publication-ready asset.

Do not automatically promote recovered illustrations to approved production candidates.

An accepted artistic direction is not equivalent to final artwork approval.

A historical PDF proof is not equivalent to KDP technical approval.

Do not manufacture missing review or approval evidence.

Preserve the existing pages 4–5 v03 candidate and its unapproved status.

## 11. Storage and housekeeping

The export is large. Follow the established final housekeeping policy.

Preserve all unique original artwork and required provenance.

Avoid unnecessary physical duplication.

For oversized historical comparison PDFs:

- Assess whether they contain unique evidence.
- Preserve required original evidence.
- Prefer lightweight review derivatives for routine use.
- Document any proposed exclusions from Git tracking.
- Do not delete historical evidence merely to reduce storage.

Keep incoming ZIP packages unchanged until separate backups are verified.

Do not automatically add the entire 529 MB export to Git.

Identify files approaching or exceeding GitHub individual file-size limits.

Report the recommended Git checkpoint size and whether the newly recovered materials justify reconsidering the current storage strategy.

Do not install or activate Git LFS without owner authorization.

Remove only temporary extraction derivatives that are demonstrably redundant and safe to remove under the existing housekeeping policy.

## 12. Refresh production dashboard

Update the authoritative production tracker and regenerate the existing dashboard.

For affected production units, display or link to:

- Newly recovered references.
- Historical artwork inventory.
- Latest identifiable illustration.
- Latest explicitly approved illustration, where available.
- Current creative status.
- Technical approval status.
- Updated production brief.
- Updated startup prompt.
- Outstanding corrections.
- Outstanding owner decisions.

Verify that starting a fresh production conversation for an affected unit provides access to all relevant recovered context.

Reuse the existing dashboard implementation rather than creating a separate system.

## 13. Final verification

Run the complete existing regression test suite.

Verify:

- All 23 production units remain present.
- All 42 physical pages remain represented exactly once.
- All 23 startup prompts remain available.
- Affected production prompts incorporate recovered creative instructions.
- Existing protected asset checksums remain valid.
- Recovered original artwork checksums match.
- No existing approved assets were overwritten.
- No unapproved assets were promoted.
- Existing pages 4–5 v03 remains accessible and unapproved.
- Relevant repository links resolve.
- Dashboard regeneration succeeds.
- Draft and historical assets cannot enter final publishing assembly without the required approval gates.
- Existing studio functionality has not regressed.

Report limitations honestly.

## 14. Final report

Save an assignment_11_handover.md in the appropriate repository documentation location.

Provide:

### Import summary

- Packages discovered.
- Archive entries inspected.
- Checksum verification results.
- Exact duplicates identified.
- Unique new assets imported.
- Newly recovered original artwork.
- Previously missing materials recovered.
- Historical PDFs preserved.
- Storage impact.

### Prompt recovery summary

For each affected production unit, report:

- Exact historical generation prompts recovered.
- Exact editing prompts recovered.
- Owner instructions recovered.
- Reconstructed guidance identified.
- Active production prompt updates.
- Missing historical instructions.

### Production readiness summary

For each affected unit, report:

- Latest identifiable artwork.
- Creative approval status.
- Technical approval status.
- Outstanding corrections.
- Missing materials.
- Whether its individual production session can now begin with sufficient context.

### Master requirements

Report:

- Newly integrated requirements.
- Existing requirements confirmed.
- Conflicts requiring owner decisions.

### Repository verification

Report:

- Regression test results.
- Protected asset verification.
- Dashboard regeneration results.
- Workspace size before and after.
- Proposed Git checkpoint contents and size.
- Large-file concerns.
- Final Git status.

## 15. Restrictions

Do not generate new book artwork.

Do not redesign or correct individual pages.

Do not approve any recovered illustration on behalf of the owner.

Do not recreate missing historical prompts and present them as originals.

Do not remove original incoming ZIP packages.

Do not overwrite existing production candidates.

Do not unnecessarily rebuild existing infrastructure.

Do not install software.

Do not stage, commit, push or rewrite Git history.

Complete the import and verification in this assignment, then present the final report for owner review.