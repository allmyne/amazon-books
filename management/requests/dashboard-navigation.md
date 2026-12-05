# Assignment 11 — Dashboard correction and verification

Assignment 11 reports successful import of the recovered creative materials and dashboard regeneration. However, the dashboard visible to the owner is still not updated.

Investigate and correct this issue.

## 1. Diagnose the problem

- Identify the canonical production-dashboard.html file.
- Check whether multiple dashboard copies exist.
- Verify that the dashboard generator reads the updated production tracker, reference inventories and production briefs.
- Determine whether the newly imported artwork is actually included in the generated dashboard.
- Check for stale HTML, outdated references, incorrect relative paths or cached content.
- Identify the root cause rather than simply regenerating the same HTML again.

## 2. Update the dashboard content

The dashboard must visibly reflect the results of Assignment 11.

For each of the 23 production units, display:

- Page numbers and chapter title.
- Current production status.
- Latest identifiable artwork thumbnail, when available.
- Latest artistically approved artwork, when available.
- Number of recovered historical illustrations.
- Available historical PDF proofs.
- Creative approval status.
- Technical approval status.
- Outstanding corrections.
- Updated production brief.
- Copyable startup prompt.
- Resume prompt, where applicable.
- Links to relevant artwork and production documents.

Pay particular attention to pages 8–17 and the other affected production units.

The latest corrected page 16 illustration must be visible and clearly marked as awaiting approval.

Do not confuse recovered historical artwork with approved production candidates.

## 3. Improve dashboard usability

The dashboard should be the primary navigation interface for the publishing studio, rather than relying on the ChatGPT Work sidebar.

Ensure that:

- All 23 production units are permanently sorted by physical page number.
- Page previews are visually prominent.
- Information is compact and easy to navigate.
- Historical artwork can be accessed without cluttering the main overview.
- Startup prompts are easy to locate and copy.
- Artwork and PDF links resolve correctly.
- The dashboard displays its last regeneration timestamp.
- The dashboard works locally without requiring a web server.

Investigate whether persistent direct links to individual Work conversations are supported. Add this functionality only if it can be implemented reliably. Do not invent conversation URLs.

Reuse the existing dashboard architecture. Do not create a competing dashboard.

## 4. Prevent recurrence

Ensure that the production workflow updates the authoritative tracker and regenerates the canonical dashboard whenever:

- New artwork is generated or imported.
- A candidate is revised.
- Creative feedback is recorded.
- Approval status changes.
- A production brief or startup prompt changes.
- A production unit is completed.

Add appropriate regression tests to verify that updated production data appears in the generated HTML, not merely that the generator runs successfully.

## 5. Verification

Verify all 23 production units and all 42 pages.

Verify that
