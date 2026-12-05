# Assignment 11 handover — Incremental creative recovery and import

Completed the import and verification on 2026-12-05. The historical materials are linked from the current per-unit briefs, reference inventories and startup prompts. Use the refreshed [production dashboard](production-dashboard.html) to open the relevant brief and reference inventory.

## Import and storage

| Result | Verified value |
|---|---:|
| ZIP packages found under `incoming/incoming_incremental/` | 13 |
| Submitted ZIP bytes | 553,998,089 |
| Archive entries and ZIP CRC checks | 218 |
| Expanded member bytes | 587,156,229 |
| Supplied asset inventory rows verified | 206 |
| Supplied SHA-256 manifest entries verified | 217 |
| Members reusing existing canonical SHA-256 matches | 9 |
| Unique new files written byte for byte | 209 |
| New exact source bytes | 576,141,536 |
| Historical illustration or intermediate files classified | 143 |
| Historical PDF proofs preserved | 16 |
| PDF proof bytes | 147,532,648 |

All 218 paths were checked before extraction. No unsafe paths, conflicting archive destinations or checksum mismatches were found. The supplied inventory omits 12 documentation and manifest entries. The checksum manifest covers every other member, and the importer computed the manifest’s own digest as well. The ZIP folder name differs from the original assignment specification. The 13 files discovered in the authorized workspace are recorded under their actual paths.

Recovered face and costume variants, launch and orbit layouts, Sun portraits and panoramas, Moon inset and layout proofs, Solar System guides and continuous proof, Mercury landscape proofs and Venus proof history are now available. The [incremental source index](sources/incremental-recovery/README.md) links the archive hashes, per-member import mapping, owner excerpts and lightweight contact sheets. The nine canonical matches include the existing blank and page-3 folios, the existing launch panoramic benchmark and six master-source duplicates. Earlier art was associated by visible content where possible, with ambiguous motifs and book-wide concepts labeled separately. Similar imagery was kept distinct unless the bytes matched.

Workspace allocated size including Git and the incoming ZIPs rose from 1,176,624 KiB to about 1,742,928 KiB (1.20 to 1.78 GB). Git remained about 123,884 KiB. Temporary staging copies were removed after verification. Incoming ZIPs were preserved unchanged and remain ignored.

The fully portable checkpoint would contain approximately **580 MB** of changed-file payload before Git compression. Include the updated working documents, dashboard, contact sheets, inventories, original artwork and the historical proofs required by the active reference links. The largest imported member is `Solar_08_09_Margins_Proof.pdf` at 26,085,422 bytes, below the repository’s documented ordinary-Git warning threshold. The checkpoint would still substantially enlarge the repository. Keep the 13 raw ZIP wrappers and temporary review derivatives out of Git. Before choosing a smaller checkpoint, agree an archive-and-restore location and update the affected live links so a fresh clone has usable references. Long-term storage or Git LFS merits reconsideration if similarly large recoveries recur. Separate backups were outside the audit.

## Prompt recovery and production readiness

The export contains **no recoverable verbatim effective page-level generation or edit prompts** for these units. The Venus generation metadata prompt fields were reported empty. The book-wide master prompt is historical and was preserved. Earlier pilot prompts already held in the studio remain distinct. All quoted instructions and transcriptions stay verbatim in the preserved source notes. Each affected brief and illustration prompt now carries consolidated guidance and points to its provenance.

| Unit | Recovered guidance and applicable updates | Visual and technical status |
|---|---|---|
| P03 | Match the designated page-3 master, full-body mission staging and writing fields. Additional variants are visually associated by title. No incremental owner transcript or tool prompt was recovered. | Ready for its production session using the current master. Exact variant chronology and any other file’s approval remain unresolved. |
| P04–05 | Use the preserved v03 as the active starting point. Earlier countdown and hangar images add comparison context. Existing exact pilot records supply creative direction. | v03 verified and unapproved. Owner review of page 5 balance and expressive lettering, folio separation, and later native print detail remains open. |
| P06–07 | Historical variants show orbit layouts, a station-routine checklist and an observation/sunrise prompt. Exact owner text and prompt still unavailable. | The named panorama is identified. Owner approval is not bound to its exact bytes. Ready for a reference-selection session. |
| P08–09 | Reconstructed recovery adds a centered page 8 facts panel, unchecked page 9 safety checklist, empty drawing response and rejection of mirrored bands. | Earlier portrait direction was accepted, exact files unresolved. Historical single-page proofs are recovered. Owner needs to settle portraits versus the panorama proposed in setup, then approve exact facts and safe observing wording. |
| P10–11 | Recovered summaries preserve the enlarged Earth left of center, lander, rover, closed helmets, lunar discovery log and pounds-only weight example. Remove the phase inset and drawing box from active production guidance. | Preferred generation ID is recorded and exact filename association unresolved. Inset and layout proofs are historical. The unit can start with file selection and copy/safety review, including the gravity panel at the fold. |
| P12–13 | Verbatim owner excerpts preserve the continuous spread, astronaut and craft left, eight planets, no duplicate Earth or scale box, one feelings checklist, Mercury transition and a curved asteroid belt in the background. | Curved belt direction accepted. The full print proof was rejected for blurred bands. The continuous later proof is identifiable and has no final technical approval. The unit can begin with reference selection, exact feelings text and complete star-clearance review. |
| P14–15 | Verbatim owner excerpt gives “Mercury” as the single displayed title in a continuous rocky landscape. Recovered proposals add data, extreme temperature equipment choices, a solar day fact and a discovery log. Restore hair, remove the moon-like object and move panels inward. | Historical named proof and alternatives recovered. The exact final variant, native print detail and margin status remain open. The unit can begin with these proofs and the content corrections. |
| P16–17 | Preserve the boy inside the spacecraft pointing toward Venus through the window, the visible planets and unchanged relative Venus size. Use the actual page 3 reference. Reject border bands and distortion. Page 17 greenhouse and backward rotation text is proposed. | Latest corrected page 16 artwork is identifiable and unapproved. Previous PDFs remain separate. No art or PDF for page 17 and no PDF matching the corrected page 16 art were identified. The owner needs to confirm likeness, format and page 17 scope before generation. |

### Latest identified Venus illustration

The [recovered native page 16 artwork](sources/incremental-recovery/PAGES/P16_P17/original_artwork/a_vibrant_polished_highly_detailed_cartoon_educa.png) is 1102 × 1427 px. Its SHA-256 is `e2ae7e1b57d29c7b62966cbe5cde8ca1d0d7a3db95270ed8129dcd839f612fd9`. The [original recovery notes](sources/incremental-recovery/PAGES/P16_P17/recovery_notes.md) tie it to generation `9d4a1e2c-cde9-4632-bd85-ed2350a6846a` after the owner requested likeness correction, and the contact sheet distinguishes it from earlier portraits. The bordered proof was rejected. The later full-bleed PDF has reported horizontal compression and predates the latest correction. This import records those historical findings and supplies no new technical or artistic approval.

## Master requirements and owner decisions

The 42-page structure and current trim/bleed settings were confirmed. The Book Bible now states natural full bleed with no artificial edge bands or distortion, direct likeness comparison with the actual page 3 artwork, safety for whole panels and folios, and the distinction between native and resampled pixels. It also records the recovered US-customary-first convention and the pounds-only lunar example. Owner artistic direction, technical verification, independent review and publication approval remain recorded separately.

For new composition on the recovered panoramas, the documented central 15% zone is applied as owner creative guidance alongside the existing one-inch engine minimum and 0.5-inch safe distances. On the 12.25-inch canvas this centered zone is 1.8375 inches wide. Its scope for other units and already-preserved drafts awaits owner confirmation. The Sun portrait and Venus pairing decisions remain with their unit sessions. No exact layout coordinates were inferred from historic proofs.

## Verification and Git status

- **51 regression tests passed** in 59.985 seconds, including the historical/draft publication-gate and manifest checks.
- Verified all 218 resolved source mappings and archive digests, the 84 original inventory records and 74 protected baseline hashes. All tested production/approval states matched the preceding checkpoint. No production artwork or active candidate PDF was modified.
- All 23 units, 23 startup prompts and pages 1–42 appear exactly once. The existing dashboard regenerated successfully and the prompt, brief and reference link tests passed. Individual startup prompts now direct future sessions to the incremental evidence.
- The [portable pages 4–5 v03 PDF](spreads/P04_P05/versions/v03/creative-draft/candidate.pdf) remains accessible and unapproved. Its candidate ID and all six replayed preview hashes matched.
- Changes remain unstaged on `main`, based on checkpoint `6da762b`. The local `origin/main` reference was aligned at audit time. No commit, push or history rewrite was performed.

## Dashboard correction

The workspace contains one canonical dashboard. Assignment 11 updated the tracker and regenerated its status text, but the original generator only built images from the pre-import comparison mappings. It did not consume the imported artwork paths or recovery asset inventory. The dashboard now displays the recovered previews and proof links, labels the corrected Venus illustration as awaiting artistic approval, and keeps the existing v03 draft prominent. See the [production guide](production-guide.md) for the refresh and freshness commands.
