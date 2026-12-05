---
name: review-spread
description: Independently evaluate the actual PDF and previews of an exact page or spread candidate against print, editorial, visual, and continuity requirements.
---

# Review a spread independently

1. Initialize under [AGENTS.md](../../../AGENTS.md) in a context that did not produce or revise this candidate. Follow the [review policy](../../../standards/review_policy.md). Read the handoff, its applicable requirements and reference revisions. Verify the candidate and source checksums and replay the recorded PDF previews with `verify-handoff` as described in the [workflow](../../../standards/production_workflow.md#independent-handoff). Record missing applicable inputs or permissions as BLOCKED.
2. Inspect the actual PDF-derived page previews at reading scale and, for a spread, the combined preview and the gutter at sufficient zoom. Use matching approved references and adjacent pages. Evaluate the render from evidence independent of the producer's subjective assessment. Where required by the unit, verify both comparison PDFs, the exact source identities, equal scale and consistent guide geometry against the actual candidate and originals. Use the clean and technical views to assess the change independently and document any compromised fidelity, unsafe placement or unexplained content differences. Missing or mismatched required comparison evidence blocks review. Use the [studio creative review guidance](../../../standards/production_workflow.md#creative-review) and the unit brief to determine the applicable package.

| Category | Checks |
|---|---|
| Technical | Page dimensions, bleed, safe margins, gutter, effective image resolution, legibility, fonts and embedding, folio placement and relevant preflight findings. Apply the book’s visual clearance and panel-fit rules to essential features and usable areas, including those embedded in raster artwork. |
| Editorial | Exact approved wording, spelling, grammar, required locale, age fit, educational objectives, instructions and activities, completeness and factual accuracy. Use permitted authoritative sources where necessary. Report required verification that could not be completed. |
| Visual | Commercial illustration quality, character fidelity, color and lighting, composition, seam continuity, decorative panels, typography and hierarchy, artwork and information balance, readability and artifacts. Compare approved references. |
| Continuity | Adjacent pages, story and learning progression, reused components, folio styling and book identity. Document inapplicability and precise reference versions. |

3. Record an overall PASS, FAIL, WARNING or BLOCKED under studio precedence. Each finding includes category, status, rule, page or region, observed evidence, expected result and recommended correction. Include book/unit IDs, candidate and PDF hashes, physical pages, name/date, separate review context, exact handoff path and digest. Record warnings and unresolved evidence explicitly. Follow the [report format](../../../standards/production_workflow.md#review-and-approval-records).
4. Write only to the designated review destination, or return the report for the owner to place there. Leave the PDF, artwork, layout, editorial sources and tracker untouched. Record actual restrictions on access. The reviewer may recommend approval. The human owner authorizes the exact passing candidate separately.

Use the [studio quality modes](../../../standards/production_workflow.md#quality-modes) to distinguish creative evidence from a final-print candidate. A final publishing review requires an explicit final-print bundle. Check its raster provenance and any visually verified fixed display lettering.
