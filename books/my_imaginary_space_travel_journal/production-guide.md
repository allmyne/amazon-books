# Producing one page or spread in Work

1. Open the [production dashboard](production-dashboard.html) and choose a unit.
2. Open a new Work conversation with this repository selected and paste that unit’s startup prompt. Use one producer conversation per unit.
3. Review any essential creative decisions the producer raises. Once those decisions and any artwork authorization are recorded, review the lightweight candidate and the clean and technical PDF-derived views.
4. Give feedback in ordinary language. Identify the page or feature and say what you accept or want changed. Repeat as needed until the creative direction is accepted.
5. The producer prepares and validates the final-print candidate when required inputs are resolved. An authorized fresh independent reviewer inspects the exact PDF and PDF-derived previews. Record the review against its hash-bound handoff.
6. Approve the exact passing candidate explicitly, including the candidate ID, PDF hash and review digest. Resolve or explicitly accept open warnings under the studio review policy.

The dashboard is a read-only view of [production status](production_status.yaml) and the unit briefs. The startup prompts are files for manual use. When status changes, record it in the tracker and refresh the view from the verified repository root:

```sh
python3 -B -m tools.book_engine.dashboard books/my_imaginary_space_travel_journal
```

## Recording creative feedback

| Scope | Example | Where to record the decision |
|---|---|---|
| Current candidate | Keep the left artwork in this revision and adjust the rocket on the right. | Candidate-specific notes in `versions/` or the designated review record, with its exact candidate ID. |
| One production unit | Keep the page 13 feelings response as a single field. | The unit’s requirements or editorial decision file, linked from its production brief. |
| Entire book | Use the same gold star profile across the journal. | The Book Bible and book decision log, with an impact check on any already approved units. |
| Entire publishing studio | Use lightweight clean and technical proofs for creative feedback. | The applicable studio standard or workflow, with a record of the owner’s approval and affected scopes. |

A plain-language decision is enough to start. The producer records the applicable scope and precise wording in the repository before relying on it. If the level is ambiguous and the distinction affects other units or books, resolve the scope with the owner. See the [review policy](../../standards/review_policy.md) for role boundaries and exact approval requirements.

Use the [final housekeeping handover](final_housekeeping_handover.md#owner-commands) for the local dashboard, per-unit startup and preserved v03 resume commands. Follow the [studio storage and housekeeping workflow](../../standards/production_workflow.md#storage-and-housekeeping) after each production session.
