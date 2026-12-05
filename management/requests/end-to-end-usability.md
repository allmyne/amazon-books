# Production workflow — End-to-end usability preparation

We are about to perform the first real end-to-end production test using a fresh Work conversation.

The intended owner experience is:

1. Open the production dashboard.
2. Select a page or spread.
3. Copy its startup prompt.
4. Create a new Work conversation within the Amazon books project.
5. Paste the startup prompt.
6. Review the creative proposal.
7. Generate artwork.
8. Provide creative feedback and request revisions.
9. Review the updated artwork and text.
10. Return to the dashboard and see the latest production state, artwork, text and instructions.

Prepare the existing studio to reliably support this complete workflow.

## A. Automatic initialization

Improve the common startup prompt template for all 23 production units.

Every startup prompt must instruct a fresh agent to:

- Verify the authorized workspace.
- Read root AGENTS.md.
- Explicitly load the applicable production skill.
- Load the relevant Book Bible and book-level requirements.
- Load the individual production brief and unit files.
- Retrieve master character references and applicable visual references.
- Retrieve historical generation prompts, editing instructions and owner feedback, where available.
- Read the current production status and existing revision history.
- Resume from the latest documented production state.
- Preserve approved content and established design decisions.
- Avoid asking the owner to repeat documented information.
- Surface only essential unresolved creative decisions and genuine blockers.

Keep startup prompts concise. They should reference authoritative documentation rather than duplicate all permanent rules.

## B. Persistent creative knowledge

Update the applicable production workflows so that meaningful production progress is automatically preserved in the repository.

After each material revision, save:

- The latest original artwork at its available native resolution.
- The current editorial text.
- The latest consolidated illustration prompt.
- Exact generation or editing instructions, where accessible.
- Owner feedback.
- Accepted and rejected creative decisions.
- Revision history.
- Relevant layout information.
- Current approval status.
- Outstanding corrections.
- Updated production brief, where applicable.

Distinguish exact historical prompts from reconstructed or consolidated prompt guidance.

A new conversation must be able to resume production from these records without requiring the previous conversation transcript.

Do not overwrite earlier meaningful artwork versions or approved assets.

## C. Automatic dashboard synchronization

Make dashboard synchronization a mandatory part of the production workflow.

After every successfully saved material change, update the authoritative production tracker and regenerate the canonical dashboard.

This must apply to:

- First artwork generation.
- Artwork revisions.
- Editorial text changes.
- Illustration prompt changes.
- Creative feedback.
- Approval decisions.
- Technical review results.
- Final production completion.

The owner must not need to separately ask for a dashboard update.

Regeneration must reflect the actual persisted production state. Do not mark an operation as complete if the dashboard update failed.

## D. Dashboard presentation

For each production unit, provide a compact, visually organized overview containing:

- Physical page numbers and chapter title.
- Latest artwork thumbnail.
- Latest revision identifier.
- Current creative and technical status.
- Last material update.
- Outstanding corrections.
- Copyable startup or resume prompt.

Provide expandable details or linked documents for:

- Current editorial text.
- Latest consolidated illustration prompt.
- Historical generation and editing prompts.
- Owner feedback.
- Artwork revision history.
- Previous artwork versions.
- PDF previews.
- Production brief.
- Approval evidence.

Clearly distinguish the latest generated artwork from the latest approved artwork.

Keep the dashboard permanently sorted by physical page number.

Avoid cluttering the main overview with full historical records.

Use lightweight thumbnail derivatives and preserve original artwork separately.

Display the dashboard regeneration timestamp.

Keep the dashboard functional as a local HTML file without requiring a server.

## E. Single source of truth

Ensure the dashboard is a generated view of the authoritative repository records.

Do not maintain conflicting manual copies of editorial text, illustration prompts, creative decisions or production status.

Ensure the workflow updates the underlying records first and then regenerates the dashboard.

## F. Regression testing

Add or extend deterministic tests to verify:

- New artwork appears in the dashboard.
- Revised artwork replaces the current thumbnail without losing history.
- Updated editorial text is reflected.
- Updated illustration prompts are accessible.
- Owner feedback and approval status are preserved.
- Startup prompts reference the latest documented state.
- Dashboard regeneration works after material production changes.
- Historical and unapproved assets cannot bypass publication approval gates.
- Existing production records and protected assets remain intact.

Run the complete regression test suite.

## G. Project instructions

Provide a short, permanent project-level instruction block that the owner can add to the Amazon books project settings.

It should automatically initialize the studio in new conversations by directing the agent to the applicable repository instructions and workflows.

Do not duplicate the complete studio rules in the project instructions.

## H. Real end-to-end test preparation

Recommend P18_P19 — Mars: The Red Planet as the first fresh production test, subject to verifying its current documented state.

Prepare its final startup prompt through the same dashboard mechanism used for every other production unit.

Do not execute the creative production test in this management conversation.

The owner will independently open the dashboard, copy the startup prompt and create a fresh Work conversation.

Do not create a special test-only production workflow. The test must exercise the actual permanent production system.

## I. Restrictions and final report

Do not generate book artwork during this management assignment.

Do not modify existing creative approval statuses.

Do not unnecessarily rebuild the studio architecture.

Do not install software.

Follow existing security, storage, housekeeping and provenance policies.

Do not stage, commit or push changes.

Report:

- Workflow improvements.
- Dashboard improvements.
- Startup prompt improvements.
- Automatic synchronization behavior.
- Regression test results.
- Remaining limitations.
- Exact canonical dashboard path.
- Recommended project-level instructions.
- Readiness for the real end-to-end production test.