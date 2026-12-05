# Independent review and approval

Every spread requires a version-specific independent review before final owner approval. Apply this process to single pages and cover components as applicable, and review the assembled book before release. Independence means the reviewer did not produce or revise the version being reviewed.

## Responsibilities

| Role | Responsibility |
|---|---|
| Producer agent | Load applicable requirements, create or revise editable source and provide the actual exported pages, inputs, known exceptions and technical evidence. Address findings with a new revision. |
| Independent reviewer agent | Inspect the actual rendered pages at reading scale and in context. Record findings with locations and references. Leave the reviewed artifacts untouched. |
| Automated validation tools | Run deterministic checks where configured. Report measurements, evidence and unavailable or indeterminate checks. Technical checks cannot substitute for creative judgment, rights clearance or final approval. |
| Human owner | Approve requirements and exceptions, resolve conflicts and provide final approval of the exact reviewed version. When no independent agent is available, arrange a separate qualified reviewer or conduct and document an independent review if the owner did not produce that version. Final sign-off remains a distinct action. |

Independent agents, tool execution and handoffs must be available and authorized for the current session. A producer's self-check does not satisfy independent review. Without an independent review, required technical evidence, or an available owner decision, report the applicable step as BLOCKED. Manual measurements with recorded evidence may cover deterministic checks while validators are unavailable.

## Required review inputs

The producer identifies the source revision, exact render and export settings. The reviewer checks the actual render against all six inputs:

1. Applicable [Amazon KDP requirements](amazon_kdp_rules.md) and edition settings.
2. [Studio rules](studio_rules.md) and [quality standards](quality_standards.md).
3. Approved book-specific requirements.
4. Approved spread-specific requirements.
5. Approved visual references for the spread.
6. Relevant adjacent pages and their versions.

Record why a reference or adjacent page is genuinely inapplicable. If it is applicable and unavailable, report BLOCKED. Check both pages separately and as a spread, including page-turn continuity and the binding area.

## Report and disposition

Each report records book and spread IDs, displayed page numbers and physical page indices as applicable, source revision, render identifiers and hashes, requirement and reference versions, neighboring page versions, independent reviewer and date. For each check record the source, location, evidence, status and required action. Record technical checks and owner decisions separately.

| Outcome | Meaning |
|---|---|
| PASS | Applicable requirements were checked using the necessary evidence and were met. |
| FAIL | Evidence shows that an applicable mandatory requirement was violated. |
| WARNING | A concern or unmet recommendation is documented. The owner must explicitly accept or resolve open warnings before final approval. |
| BLOCKED | Applicable requirements, evidence, independent review, or a required decision are unavailable or unresolved. |

Keep all findings visible. If an aggregate outcome is required, use BLOCKED when completion is prevented, otherwise FAIL when a required check failed, otherwise WARNING when a warning remains, otherwise PASS. Approval requires no open FAIL or BLOCKED and a documented owner decision for any WARNING. A reviewer PASS is independent review evidence, not owner approval.

## Changes and conflicts

- A change to an approved page's content, artwork, layout or rendered output invalidates the approval and reviews for that version. Recheck the new version and any affected adjacent pages, cover or assembled file. Retain the superseded reports for traceability.
- A change in KDP, studio, book or spread rules triggers an impact assessment using the requirement references in prior reviews. Reassess affected pages against the new rule before relying on old approvals. Record evidence for any determination of no impact.
- Report conflicting requirements with their exact sources, versions, affected scope and possible resolutions. Apply the hierarchy in [AGENTS.md](../AGENTS.md). Surface contradictions within one level and ambiguous official KDP guidance. Mark affected work BLOCKED until rules are clarified or the owner records a valid resolution. The owner can revise internal requirements and accept recommendations. Mandatory applicable KDP rules require official clarification or a compliant design.
- Review the complete release against final edition settings and verify the assembled export matches approved versions. Record Previewer and physical proof results as applicable. The owner authorizes submission and publication.
