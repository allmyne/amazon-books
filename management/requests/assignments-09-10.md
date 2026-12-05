# ASSIGNMENTS 09–10 — Final production system refinement and complete book preparation

## 1. Objective

Complete the setup of our reusable children's book publishing studio and prepare all 23 production units of My Imaginary Space Travel Journal for individual production.

The owner has decided to defer further creative review of individual pages until the complete project setup is finished.

Do not continue iterating on the pages 4–5 pilot during this assignment.

Preserve the latest pilot candidate as an unapproved draft available for subsequent creative review.

This is the final setup milestone before individual page and spread production begins.

## 2. Session initialization

Follow root AGENTS.md and all applicable security, workspace initialization, context-management and local-tool efficiency policies.

Read the roadmap, relevant standards, production-engine documentation, reusable workflows, Book Bible, production tracker and pilot records.

Inspect the actual implementation and current Git status.

Review the results of the latest pilot revisions, including the lightweight production modes and side-by-side comparison implementation.

Do not assume that every requested improvement was successfully implemented. Verify the actual repository state.

Preserve existing uncommitted changes.

## 3. Consolidate lessons from the pilot

Review all documented pilot findings and owner feedback.

Update the reusable production workflows to incorporate the following principles.

### Commercial illustration quality

- Commercial illustration quality must not be sacrificed merely to make text editable.
- Preserve illustrated icons, decorative graphics, dimensional panels and artistic lettering.
- Before regenerating existing designs, inventory their important visual components.
- Distinguish essential visual components from optional decorations.
- Do not interpret separately editable text as a requirement to generate empty or visually simplified panels.
- Preserve approved character identity and visual continuity.

### Selective hybrid production

Use a flexible combination of:

- AI-generated illustrations.
- Integrated decorative lettering where justified.
- Separately editable body text.
- Reusable visual assets.
- Locally rendered graphical elements.
- Editable activities, checkboxes and writing lines.
- Reusable page-number components.

Record which elements are embedded in artwork and which remain editable.

Prefer local corrections when they can achieve the required visual result.

Do not automatically regenerate artwork for text-only changes.

### Layout and safety

- Plan compositions around the applicable safe area from the beginning.
- Keep essential content comfortably inside the safe-area boundaries.
- Preserve sufficient room for readable text and children's handwriting.
- Preserve continuous full-bleed backgrounds.
- Do not solve layout problems by shrinking text without approval, stretching artwork or adding artificial borders.

### Targeted revisions

When the owner approves one page of a spread but requests changes to the other, preserve the accepted page wherever technically possible.

Maintain panoramic continuity.

Avoid unnecessary changes to accepted content and artwork.

### Creative review before final production

Present lightweight creative candidates before investing in final print-quality processing.

Allow the owner to provide multiple rounds of creative feedback.

Keep creative approval separate from technical print approval and final publication approval.

## 4. Production quality modes

Verify and consolidate the existing DRAFT, DETAILED REVIEW and FINAL PRINT modes.

DRAFT:
- Default for routine creative development.
- Approximately 120 PPI review derivatives.
- Efficient image compression.
- Exact page proportions.
- Lightweight comparison documents.
- Target approximately 1–3 MB per comparison PDF.
- Clearly ineligible for final publishing assembly.

DETAILED REVIEW:
- Approximately 150–200 PPI.
- Higher-quality review derivatives.
- Used when more detailed inspection is necessary.

FINAL PRINT:
- Applicable KDP and book-specific print requirements.
- Complete technical validation.
- Independent review of the exact final candidate.
- Explicit human approval.

Preserve original image assets unchanged.

Distinguish native image resolution from resampled resolution.

Do not claim that increasing pixel dimensions creates additional native detail.

Distinguish AI image-generation quality from local PDF rendering quality.

Record the remaining native-resolution investigation as a future print-production task.

Do not regenerate approved artwork solely to increase its resolution without owner authorization.

## 5. Standard visual review deliverables

Make lightweight visual review packages a reusable production capability.

For existing artwork being regenerated, provide:

- Original left page versus regenerated left page.
- Original right page versus regenerated right page.
- Original complete panorama versus regenerated complete panorama.

For standalone pages, provide the corresponding original-versus-regenerated comparison.

For newly created pages without historical artwork, provide a clean preview and a technical review preview instead.

Support:

- Clean visual comparisons.
- Technical comparisons with trim lines, safe-area rectangles and gutter guides.
- Identical display scales and proportions.
- Clearly identified candidate versions.
- Concise summaries of changes and outstanding problems.

Use actual candidate PDF-derived previews.

Generate comparison documents locally.

Avoid unnecessary high-resolution image embedding and duplicate binary content.

Verify that the comparison builder preserves correct aspect ratios.

## 6. Prepare complete production briefs for all 23 units

Prepare the complete set of production inputs for:

P01 — Title Page
P02 — Copyright
P03 — Meet Your Mission
P04_P05 — Mission Preparation & Launch
P06_P07 — Life in Earth Orbit
P08_P09 — The Sun – Our Star
P10_P11 — Exploring the Moon
P12_P13 — Our Solar System
P14_P15 — Mercury – The Swift Planet
P16_P17 — Venus – The Greenhouse World
P18_P19 — Mars – The Red Planet
P20_P21 — Exploring Mars
P22_P23 — Asteroids & Ceres
P24_P25 — Jupiter – The Giant Planet
P26_P27 — Jupiter’s Moons
P28_P29 — Saturn – Lord of the Rings
P30_P31 — Saturn’s Moons
P32_P33 — Uranus & Neptune
P34_P35 — Pluto & the Kuiper Belt
P36_P37 — Comets & Meteors
P38_P39 — Return to Earth
P40_P41 — My Space Explorer Memories
P42 — Certificate of Solar System Exploration

Preserve the approved 42-page structure.

Use the recovered original educational material, master documents, approved decisions, historical artwork and spread-specific revision instructions.

Do not freely restructure the book.

For every production unit, prepare or complete:

- Educational objectives.
- Source-backed content requirements.
- Existing approved wording, where available.
- Proposed wording for missing content.
- Scientific and factual verification requirements.
- Proposed interactive activities.
- Detailed illustration concept.
- Required visual-component inventory.
- Character and environment requirements.
- Relevant visual references.
- Proposed illustration generation prompt.
- Layout and safe-area requirements.
- Connections to adjacent pages.
- Outstanding creative decisions.
- Production acceptance criteria.
- Individual startup prompt.

Clearly distinguish approved requirements from proposed content.

Do not invent historical approvals.

Do not treat newly proposed editorial content as owner-approved.

If exact wording cannot be recovered, prepare a source-backed proposal for review during that unit's production session.

If scientific verification cannot be completed, mark the relevant claim as requiring verification before approval.

## 7. Make every production unit independently usable

Each production folder should be sufficiently complete for a fresh Work session to understand and produce the requested unit without reading previous conversations.

Reuse the existing folder structure and authoritative files.

Ensure each unit contains or references:

- AGENTS.md
- requirements.md
- content.md
- illustration_prompt.md
- layout.json
- references/
- versions/
- reviews/
- approved/

Add a concise production brief and startup prompt where useful.

Do not duplicate book-wide requirements unnecessarily.

Use repository-relative paths.

Do not fabricate exact layout coordinates for artwork that does not yet exist.

Use proposed layout regions and clearly marked unresolved parameters where appropriate.

A new producer session must be able to identify exactly what to preserve, what to propose, what to generate and what requires owner approval.

## 8. Prepare individual conversation startup prompts

Create one concise startup prompt for each of the 23 production units.

Each prompt should instruct the agent to:

- Read root AGENTS.md.
- Use workflows/skills/produce-spread/SKILL.md.
- Load the relevant production unit.
- Load applicable book and studio requirements.
- Preserve existing approved content and references.
- Present any essential unresolved creative decisions.
- Produce or revise a lightweight draft when the required decisions are resolved.
- Present the visual review package.
- Await owner feedback before final print production.

The owner should not need to repeat the book-wide instructions.

Use a separate producer conversation for each production unit.

Use the verified fresh delegated reviewer capability where appropriate.

If automatic conversation creation is unavailable, provide the individual startup prompts for manual use.

Do not claim that conversations have been created unless they actually exist.

Do not create all production conversations during this setup assignment.

## 9. Create a central production dashboard

Create one convenient owner-facing dashboard for managing the entire book.

Prefer a lightweight, self-contained local HTML document or another simple locally supported format.

The dashboard should contain all 23 production units in reading order.

For every unit, show:

- Page numbers.
- Chapter title.
- Current production status.
- Available historical reference artwork.
- Latest draft candidate, if available.
- Outstanding owner decisions.
- Creative approval status.
- Technical validation status.
- Independent review status.
- Final approval status.
- Link to the production brief.
- A readily copyable startup prompt.

Use small thumbnails rather than embedding full-resolution assets.

Generate the dashboard from authoritative project records wherever practical.

Do not create a competing manually maintained production tracker.

Provide a deterministic local command for refreshing the dashboard.

The dashboard must not require a web server, external service or additional software installation.

## 10. Simplify the owner's everyday workflow

Document the intended workflow after setup:

1. Open the production dashboard.
2. Select a page or spread.
3. Open a new Work conversation.
4. Submit its short startup prompt.
5. Review the lightweight candidate.
6. Give creative feedback using ordinary natural language.
7. Repeat until the design is accepted.
8. Prepare final print-quality output at the appropriate stage.
9. Perform independent review and technical validation.
10. Obtain explicit owner approval.

Explain how to record feedback at the appropriate scope:

- Current candidate only.
- Individual spread.
- Entire book.
- Entire publishing studio.

Ensure that consequential decisions persist in repository files rather than only in conversation history.

## 11. Verify the complete setup

Run the complete existing regression test suite.

Add focused tests for any new deterministic functionality.

Verify:

- All 42 pages are represented exactly once.
- All 23 production units have usable production briefs.
- All 23 startup prompts reference the correct units.
- All relevant source and reference links resolve.
- Original assets remain byte-for-byte unchanged.
- Production status accurately distinguishes drafts and approvals.
- Draft candidates cannot enter final publishing assembly.
- Review documents preserve correct proportions.
- Lightweight review generation does not modify original artwork.
- The independent-review workflow remains intact.
- All persistent requirements are correctly scoped.
- The dashboard can be regenerated locally.

Do not weaken security, validation or approval gates.

## 12. Git and storage preparation

Review all current changes, including the uncommitted pilot work.

Preserve original assets and meaningful candidate history.

Exclude unnecessary reproducible outputs, caches and temporary files from Git according to the existing storage policy.

Do not delete valuable artwork merely to reduce repository size.

Report:

- Expected checkpoint size.
- New binary asset sizes.
- Largest files.
- Proposed tracked and ignored outputs.
- Whether the current ordinary Git storage strategy remains suitable.

Do not stage, commit or push changes.

## 13. Scope restrictions

Do not:

- Generate additional book artwork.
- Continue revising pages 4–5.
- Produce the remaining book pages.
- Mark any unapproved candidate as approved.
- Resolve outstanding creative decisions on behalf of the owner.
- Finalize book-wide typography without approval.
- Produce final print-quality PDFs.
- Install software or plugins.
- Access unrelated files.
- Request expanded permissions.

Complete all unambiguous setup work autonomously.

Record unresolved creative questions in the relevant production unit so they can be handled during individual production sessions.

## 14. Final handover

Provide:

1. Summary of lessons incorporated from the pilot.
2. Verified production-engine and workflow capabilities.
3. Automated test results.
4. Complete inventory of the 23 prepared production units.
5. Production dashboard.
6. Individual startup prompts.
7. Outstanding creative decisions by production unit.
8. Remaining technical limitations.
9. Git checkpoint audit.
10. Assessment of readiness for individual book production.

Update ROADMAP.md to mark the final setup milestone appropriately.

The objective is to finish the infrastructure and preparation phase so the owner can subsequently work page by page, focusing on creative direction rather than project setup.