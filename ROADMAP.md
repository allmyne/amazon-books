# Publishing studio roadmap

The [studio management index](STUDIO_MANAGEMENT.md) records management decisions and the next production acceptance test.

| Milestone | Status | Deliverable |
|---|---|---|
| Workspace and repository scaffold | Established | Root security policy, shared directories and Git rules. |
| Shared paperback foundation | Established | Official KDP reference, check data, studio and quality rules, independent review policy. |
| First book definition and source import | Reconciled from supplied material | [My Imaginary Space Travel Journal](books/my_imaginary_space_travel_journal/README.md) is the selected book. Edition, 42-page map, sources and legacy findings are recorded. The [handover](books/my_imaginary_space_travel_journal/assignment_04_handover.md) lists gaps by stage. |
| Reusable production engine | Implemented, tested and checkpoint-audited with synthetic fixtures | [Engine and commands](tools/README.md), [Assignment 05 handover](books/my_imaginary_space_travel_journal/assignment_05_handover.md), exact geometry, editable typography, candidate provenance, technical preflight and assembly gates. |
| Reusable production and review workflows | Implemented and exercised with a fresh reviewer on synthetic evidence | [Workflow guide](standards/production_workflow.md), [platform findings](standards/production_workflow_capabilities.md) and [Assignment 06 handover](books/my_imaginary_space_travel_journal/assignment_06_handover.md). |

## Setup milestones and upcoming production

| Assignment | Milestone | Outcome |
|---|---|---|
| 07 | Detailed pilot preparation and creative decisions | [Visual owner decision package](books/my_imaginary_space_travel_journal/spreads/P04_P05/reviews/assignment-07/owner-decision-package.pdf) and [production brief](books/my_imaginary_space_travel_journal/spreads/P04_P05/reviews/assignment-07/production-brief.md) prepared and reviewed. Safe-area composition approved. Pilot editorial, provisional type, composition and generation authorized by the owner. |
| 08 | Produce and independently review the real pages 4–5 pilot | Revision 03 is preserved as an unapproved draft. Owner creative feedback is deferred to the unit session. Revisions 01–02 remain retained. [Handover](books/my_imaginary_space_travel_journal/spreads/P04_P05/versions/v03/handover.md) |
| 09 | Refine the production system based on pilot results | Setup complete. Verified reusable [creative review packages](tools/README.md#creative-review-packages), quality modes and publishing gates. Genuine print-native resolution remains a production task. |
| 10 | Prepare complete production briefs and startup prompts | Final setup complete. The [dashboard](books/my_imaginary_space_travel_journal/production-dashboard.html) indexes all 23 briefs and startup prompts covering 42 pages. See the [handover](books/my_imaginary_space_travel_journal/assignment_09_10_handover.md). |
| Final housekeeping | Completed and checkpointed | [Cleanup and owner handover](books/my_imaginary_space_travel_journal/final_housekeeping_handover.md). The setup checkpoint is `6da762b`. |
| 11 | Incremental creative recovery and import | [Assignment 11 reconciliation](books/my_imaginary_space_travel_journal/assignment_11_handover.md). Use the updated references, briefs and recorded decisions in the individual sessions. |
| Desktop dashboard | Canonical HTML rendered in the desktop browser | The existing self-contained dashboard works over a restricted loopback preview. Fresh Dashboard startup was denied at loopback bind; a conversation-independent access investigation is proposed and deferred. Native clipboard remains unverified. [Dashboard access investigation](STUDIO_MANAGEMENT.md#dashboard-access-investigation) |
| Management continuity | Repository startup and history indexed | The dashboard exposes the management startup prompt and archived requests. Historical recovery gaps and the verification scope are recorded in [management history](management/history.md). |
| Production pilot | Fresh Work acceptance test | Use P18–19 in a separate Work conversation after confirming its essential creative choices. Verify real dashboard writeback and fresh-session resume. [Acceptance criteria](STUDIO_MANAGEMENT.md#mars-end-to-end-acceptance-test) |
| Production | Full book production | Run individual production and independent review sessions, resolve findings and record owner approvals against the exact candidates. |
| 12 | Final book review, cover production and KDP publishing package | Review the assembled book, produce and review the cover, validate the package in KDP Previewer and proof as applicable, and obtain owner release authorization. |

## Outstanding decisions

- Capture owner feedback on the [revision 03 draft](books/my_imaginary_space_travel_journal/spreads/P04_P05/versions/v03/handover.md). Resolve print artwork resolution and confirm the independent reviewer and exact handoff before review.
- Keep the raw source packages separately backed up under the approved ordinary Git storage strategy. Reassess storage as production artwork and revision history accumulate. Evaluate editable production formats and the final review package after testing.
- Confirm KDP marketplace and publication metadata at release and continue editorial review and fact-checking as each affected unit enters production.
