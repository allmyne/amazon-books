# Studio rules

Apply the [root instruction hierarchy](../AGENTS.md). Use the [KDP standard](amazon_kdp_rules.md) for print and submission requirements, the [quality standard](quality_standards.md) for evaluation criteria, and the [review policy](review_policy.md) for approval.

## Editorial and production

- Aim for commercial-quality children's books with a clear audience, a coherent reading experience and a finish suitable for sale. Define the reading age and the book's purpose before production.
- Use American English by default. A book brief may specify another language or locale. Apply it consistently to text, labels and punctuation, and confirm KDP support.
- Define book-wide decisions once in the book brief and approved references. Spread briefs link to those decisions and record only the changes, exceptions and requirements relevant to the spread.
- Maintain separate editable artwork, typography and layout in source files or layers. Keep illustrations free of final lettering where practical, and record any approved exception. Track fonts and asset dependencies by licensed source or by an authorized portable copy.
- Retain the illustration prompt, applicable generation or editing settings, reference assets or reproducible authorized references, known origin, and the link from each final illustration to its source. Record AI provenance for the owner’s KDP disclosure.
- Preserve approved artwork and layouts. Produce revisions as new versions and retain the approved revision until its replacement has passed review and received owner approval.

## Files and portability

- Store book briefs, spread requirements, approval records and editable source files under the relevant book directory when one exists. Use repository-relative references, portable filenames and durable IDs. Avoid machine-specific paths, inconsistent casing and filenames that differ only by case.
- Use descriptive lowercase hyphenated filenames for new project material when practical. Name review inputs and outputs with book and spread identifiers plus an explicit revision or content digest. Use dates in ISO format when relevant.
- Keep the authoritative source and evidence needed to reproduce a book. Exclude regenerable caches and throwaway exports. Preserve an exact approved render through versioned evidence or an authorized, version-specific artifact reference with a digest and retrieval instructions.
- Record tool and font dependencies with versions and acquisition instructions. Humans approve new installations, external asset storage, Git LFS and pushes in accordance with repository policy. Never check in credentials, unlicensed assets or personal documents.
- Use Git history for durable project decisions and version tracking. Hold unapproved changes in the working tree or a proposed revision until the owner decides what to accept. Do not duplicate numeric KDP rules into book briefs when a reference plus the edition settings suffices.

## Human approval

The owner approves the book brief, visual references, substantive deviations, release versions and publication. A producer may carry out ordinary revisions within the approved brief. Follow the [review policy](review_policy.md) before calling a spread approved, replacing approved material or submitting a release.

## Production quality and preservation

Use [studio quality modes](production_quality.json) throughout production. Draft is the creative-development default. Detailed review is optional when inspecting finer detail. Select final print explicitly after creative approval and apply the full print requirements. Draft and detailed-review artifacts are review evidence only. They are ineligible for publishing assembly.

Retain the original generated and imported artwork byte-for-byte at its native resolution. Make review derivatives locally without upscaling for creative review. Downsample and compress only the derivative. Preserve page proportions, geometry and editable text. Record native pixel dimensions and effective native PPI separately from any working or resampled grid. Keep duplicate and reproducible high-resolution derivatives out of version control under the existing storage policy.

Define which lettering and graphics belong to the artwork and which should be editable or separately rendered. Preserve the commercial illustration and purposeful decorative typography. Fix live copy or a replaceable component locally where a reliable correction is possible. Document and visually check fixed lettering, with localized editing reserved for cases that require an artwork change.

Before production, inventory required visual components and identify optional decoration. Maintain commercial illustration quality across the required art, icons, dimensional containers, display lettering and character identity. Select editable, separate and embedded elements by visual purpose. Preserve accepted artwork on an adjoining page wherever feasible when correcting the other side. Check continuity at the join and compare whole folios, panel interiors and essential artwork against the safe area before and after the render.
