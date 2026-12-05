# Producing one page or spread in Work

1. Open the [production dashboard](production-dashboard.html) and choose a unit.
2. Open a new Work conversation with this repository selected and paste that unit’s startup prompt. Use one producer conversation per unit.
3. Review any essential creative decisions the producer raises. Once those decisions and any artwork authorization are recorded, review the lightweight candidate and the clean and technical PDF-derived views.
4. Give feedback in ordinary language. Identify the page or feature and say what you accept or want changed. Repeat as needed until the creative direction is accepted.
5. The producer prepares and validates the final-print candidate when required inputs are resolved. An authorized fresh independent reviewer inspects the exact PDF and PDF-derived previews. Record the review against its hash-bound handoff.
6. Approve the exact passing candidate explicitly, including the candidate ID, PDF hash and review digest. Resolve or explicitly accept open warnings under the studio review policy.

## Use the dashboard in Work

The Work attachment viewer opens the HTML source. In Studio Management, the desktop built-in browser rendered the existing canonical dashboard through a temporary, read-only loopback preview. After the dashboard was regenerated, **Reload** in the same browser tab showed the new **Last regenerated** timestamp and all 23 units. The preview serves the generated HTML, including embedded artwork and exact-PDF candidate images.

Fresh Dashboard conversations did not reproduce that access. The reported fresh test was denied permission to listen on `127.0.0.1`, and the session could not prompt for approval. The test stopped at service startup before the browser opened the site. Native paste into Work and routine cross-chat launch remain unverified. [Dashboard access investigation](../../STUDIO_MANAGEMENT.md#dashboard-access-investigation)

If the preview is unavailable in Work, ask for a unit by page number and request its formatted brief, current copy, preview images or prompt directly in the conversation. Work can also open an individually linked candidate PDF. Within a rendered dashboard, open **Startup prompt**, **Resume prompt** where present, or **Illustration prompt** to copy or select the text.

### Maintainer refresh

From the verified repository root, regenerate and check the dashboard with the existing engine.

```sh
python3 -B -m tools.book_engine.dashboard books/my_imaginary_space_travel_journal
python3 -B -m tools.book_engine.dashboard books/my_imaginary_space_travel_journal --check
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

### Artwork and conversation links

The tracker records `latest_identifiable_illustration` as a book-relative file path, with `latest_illustration_label` for context. Use `identifiable_historical_reference` for a representative older file whose exact sequence is unconfirmed. Keep a draft PDF in `latest_draft_pdf`. Record `artistically_approved_artwork` together with `artistic_approval_evidence` only when there is an exact approved file and a corresponding approval record. Optional `resume_prompt` and `outstanding_corrections` fields keep the current decision visible. Index imported artwork and proofs through the recorded recovery inventory.

Work documentation describes opening projects and syncing eligible chats across clients. ChatGPT share links are for sharing a conversation, and the available Codex sharing tool creates an immutable link. A persistent private link from the local HTML to the active Work conversation could not be verified. Use the per-unit startup or resume prompt to continue in Work. [ChatGPT Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex) · [Conversation sharing](https://help.openai.com/en/articles/7925741-sharing-conversations-and-scheduled-tasks-in-chatgpt)

For the first real end-to-end run, use the [Mars acceptance criteria](../../STUDIO_MANAGEMENT.md#mars-end-to-end-acceptance-test) and copy the P18–19 startup prompt from the canonical dashboard. The owner runs that test in a fresh Work conversation. An independent reviewer uses a separate context and the exact candidate handoff.

The unit card's **Editorial, prompts and production records** panel reads the current copy and illustration prompt directly from their authoritative files and displays the recorded history and review evidence. Update `latest_revision`, `last_material_update` (ISO date), and `last_material_update_note` with the actual change. Point `current_editorial_text` and `current_illustration_prompt` to version-specific files when applicable, and use `revision_history`, `owner_feedback`, `technical_review_record` and `final_approval_record` for direct links to recorded evidence. Leave unknown revision identities unrecorded.
