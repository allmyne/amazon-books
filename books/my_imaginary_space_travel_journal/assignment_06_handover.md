# Assignment 06 handover

Completed December 5, 2026. Assignment 05 was already committed as `c962d2a` on `main`. Assignment 06 adds the studio's reusable production and review workflows. Assignment 07 prepares the exact pages 4–5 pilot. Assignment 08 produces and reviews it.

## Deliverables

| File or area | Change |
|---|---|
| [Produce a spread](../../workflows/skills/produce-spread/SKILL.md) | Input and decision checks, versioned prompts and editable sources, engine render and validation, tracker updates, and exact independent handoff. |
| [Review a spread](../../workflows/skills/review-spread/SKILL.md) | Fresh reviewer context, PDF and preview verification, technical, editorial, visual and continuity findings, and a separate report. |
| [Review a book](../../workflows/skills/review-book/SKILL.md) | Review of the approved ordered assembly, overall continuity, cover, metadata, disclosure and release evidence. |
| [Workflow guide](../../standards/production_workflow.md) and [platform findings](../../standards/production_workflow_capabilities.md) | Everyday copyable prompts, separate-session fallback, record formats, lifecycle, correction limits, portability and capability evidence. |
| [Engine guide](../../tools/README.md), [handoff module](../../tools/book_engine/handoff.py), [CLI](../../tools/book_engine/cli.py), [assembly](../../tools/book_engine/assembly.py) and [tests](../../tools/tests/test_engine.py) | Added `prepare-handoff` and `verify-handoff`, plus publishing checks for current handoff dependencies and complete independent findings. Existing inputs, candidate manifests, preflight, preview assembly and core renderer were reused. |
| [Studio README](../../README.md), [roadmap](../../ROADMAP.md), [book README](README.md), [production tracker](production_status.yaml) and [pilot](spreads/P04_P05/pilot.md) | Recorded the new entry points, synthetic verification and the real pilot blockers. |

## Capability and workflow result

Work could read and explicitly load the repository Markdown, run the local engine, view actual PDF-derived PNGs and launch a delegated reviewer with producer history disabled. The host denied writes to `.agents/skills/`, so the three files use the repository fallback at `workflows/skills/`. No native activation for these three was established. The capability guide records the native catalog, unverified local Codex discovery and separate-conversation prompts.

The fresh reviewer received the authorized workspace, skill path, handoff path and candidate ID. It verified the exact PDF, all six previews and the dependencies, inspected the actual pages and the gutter, and returned PASS on the fixture across all four review categories. It reran verification after the final PDF-preflight check was added and obtained PASS again. The owner-facing fallback uses the same path-based handoff in a separate Work or Codex session. An owner-opened fallback session was not launched. No role-specific read-only sandbox was available. The reviewer observed shared write access and returned the report without editing the checkout. The producer saved the reviewer-authored findings at the designated ignored synthetic path with a synthetic label.

AI image generation was exposed but unused. Direct generated-image delivery to the checkout was not verified. The engine reused the installed tooling and deterministic fixture generator without real book artwork, additional software or network access from the engine.

## Lifecycle and trust

The production tracker records the stage. The candidate manifest identifies the exact render. A checksum-bound handoff identifies the applicable review inputs. A separate independent report records evidence, and a separate owner record requires explicit authorization of the exact candidate and review. Publishing continues to require a complete ordered interior, current sources and technical checks, and now also rejects stale handoff inputs, mismatched review scope and synthetic evidence. Material revisions require new evidence. The proposed limit is two autonomous correction attempts per cycle. The operator reads only applicable requirements and previews, uses targeted high-resolution evidence when needed and preserves source artwork for text fixes.

Hash checks establish byte integrity and intended record binding. Reviewer independence, completeness of selected requirements and owner authority are established by the studio outside the engine. JSON records are editable. A real complete-book review, physical proof, full PDF/X verification, publishing-mode success with genuine approvals and KDP acceptance were outside the synthetic validation.

## Verification

- All **44 tests passed** in 51.149 seconds, including the 39 existing regression tests. Tests covered skill metadata and references, available CLI commands, missing inputs, failed preflight, a substituted preview with recomputed hashes, stale dependencies, approval and date mismatches, missing owner approval on a complete interior, synthetic publishing rejection and artwork preservation on a copy edit.
- The standalone CLI fixture passed **100 automated preflight checks**. Both handoff commands passed. Preview assembly exported pages 2–3 of the dummy 24-page edition and reported the omitted pages.
- Synthetic evidence is reproducible with the [local engine example](../../tools/README.md#reproduce-the-synthetic-run) and the [handoff request](../../standards/production_workflow.md#candidate-handoff). This run used ignored `tmp/assignment-06-handoff/` for the request, exact candidate, handoff, independent report and preview.
- Synthetic candidate ID `73d161c25c9a87c2295258f5e5ed5336be4e5816041304668214f89c2b502869`.
- PDF SHA-256 `20c3e3ed4e8ca2fd8d326497add2acb5bd95f8bd538944b10404f657746ba0c1`.
- Handoff SHA-256 `99e74f37783bd5cf1a816fcb5c76fb2af4512bd2d5c175a627e62e99d1b0cf07`.

Git work was left unstaged on `main`. The stage, commit and push were outside scope. Original book assets and approved editorial content were preserved.

## Assignment 07 readiness

Assignment 07 prepares the pages 4–5 pilot and records the owner decisions in the [entry checklist](spreads/P04_P05/pilot.md#assignment-07-entry-checklist). It covers exact copy and factual scope, crew and cargo interactions, font and license, decorative panel and folio geometry, exact visual and neighboring references, authorized artwork delivery and provenance, and an independent reviewer for the actual candidate. Actual pilot production and review are assigned to Assignment 08. There is no real pilot candidate or real owner approval.

## Final checkpoint audit

All **44 regression tests passed** in 54.905 seconds. The path-loaded workflow files, local links and documented command entry points passed validation. A new CLI process verified the existing synthetic handoff and its exact PDF and six PDF-derived previews. The independent verification from the history-free reviewer was retained as the evidence for session independence. No technical reviewer write restriction was available. Both review workflows specify designated review outputs and preserve production assets.

Publishing assembly now independently regenerates previews from the candidate PDF, reusing the technical check already performed by assembly. The complete-interior regression test rejected a replacement preview even after the manifest, handoff, review and approval digests were updated. The role check now also rejects an approval using the recorded producer name, including case and whitespace variants. The existing checks for distinct reviewer and owner, current dependencies, exact approval binding, absent owner approval and synthetic evidence remain in place. Name checks and digests do not authenticate identities. The studio still verifies the actual owner decision and reviewer independence.

All 65 unique source asset hashes matched the inventory across 84 provenance rows. Git inspection confirmed no changes to original artwork or approved editorial content. Ignore rules covered incoming data, generated test and book build outputs, caches and local virtual environments. No new dependencies or machine-specific paths were found in the checkpoint contents.

The expected checkpoint is **16 text files** with nine modified and seven new. It includes the three workflows, the workflow and capability guides, the local engine integration and tests, and the studio and book handover, pilot and tracker documentation. The roadmap now records assignments 07–12, with assignment 10 as the final setup milestone. The branch is `main` at `c962d2a` with no changes staged for this checkpoint. The real pilot has not begun.
