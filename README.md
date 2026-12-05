# Amazon Books Publishing Studio

This repository is the shared source of truth for producing illustrated children's books for Amazon KDP paperback. It contains reusable publishing standards, edition-independent preflight data and the review workflow.

## Repository layout

| Path | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | Workspace security policy and instructions for agents. |
| [standards/](standards/) | KDP documentation and check data, studio rules, quality criteria and independent review policy. |
| [books/](books/) | Future book briefs, spread requirements, editable sources and versioned review evidence. |
| [templates/](templates/) | Reserved for reusable production and review templates. |
| [tools/](tools/README.md) | Offline production engine, command reference and synthetic tests. |
| [workflows/skills/](workflows/skills/) | Repository-local produce-spread, review-spread and review-book instructions. |
| [STUDIO_MANAGEMENT.md](STUDIO_MANAGEMENT.md) | Management startup, current status, and historical assignments. |
| [ROADMAP.md](ROADMAP.md) | Milestones and pending owner decisions. |

## Requirements and responsibilities

Within the root workspace security policy, apply applicable Amazon KDP requirements first, followed by studio-wide rules, book-specific requirements and spread-specific requirements. Read all applicable layers, approved visual references and relevant adjacent pages before working on a spread. Record missing or conflicting requirements in the review record.

The producer prepares the editable source and actual render. A separate reviewer evaluates that exact render without editing it. Deterministic validation provides technical evidence when available. The human owner approves the reviewed version and authorizes release. See the [review policy](standards/review_policy.md) for outcomes, evidence and reevaluation rules.

## Production workflow

Use the [studio workflow guide](standards/production_workflow.md) for owner prompts, exact handoffs, independent review and candidate-specific approval.

1. Approve a book brief and its visual references. Verify the intended KDP edition settings.
2. Define a spread's requirements, produce editable source and illustrations, and export identifiable renders.
3. Run technical preflight and independent review against all applicable inputs. Resolve findings through a new version.
4. Obtain owner approval, assemble approved spreads, and inspect the complete interior and cover in KDP Print Previewer. Check a proof when appropriate to the edition and approve the release.
5. Preserve source, provenance, approvals and release identifiers in the project history.

## Version control and large files

Use Git to carry project decisions, small source assets and review evidence across laptops. Use repository-relative paths, stable revision identifiers and documented dependencies. Keep secrets and reproducible intermediates out of history. Preserve approved originals and the ability to retrieve the exact approved renders.

Evaluate Git LFS once real artwork shows the likely size and revision frequency of binary assets. Git stores binary revisions in history and has limited visual diff support. LFS can reduce regular clone payloads but adds client setup on each laptop, remote quota considerations and a dependency on the LFS object store. The owner decides based on representative files, hosting limits and the intended backup and retrieval workflow. No LFS filters are configured.
