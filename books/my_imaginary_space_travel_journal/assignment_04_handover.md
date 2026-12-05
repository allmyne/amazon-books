# Assignment 04 handover

Baseline `87b3ca8`. Local import and reconciliation are complete for the material supplied. The author, brand, audience, 42-page Premium Color edition and 23-unit structure are intact. The original 40-page map remains source history. The new pages 12–13 shift later content two pages forward.

- [Source index](sources/source_index.md) and [asset inventory](sources/asset_inventory.csv) record ZIP checks, all 64 supplied SHA-256 digests verified, 84 source records, 65 unique file contents, and the repository destination of each.
- [Story plan](story_plan.md), [production status](production_status.yaml) and every unit record the sources, approval state, known limitations and remaining copy needs. Pages 3–7 have checked visual transcriptions. The original educational source is mapped separately for all applicable units. Source claims have been flagged for later fact-checking.
- [Book Bible](book_bible/style_guide.md), [shared original references](book_bible/references/README.md) and [technical preflight](technical_preflight.md) provide the active creative and geometric requirements. Original page 3, the pages 4–5 panorama, the two shared star PNGs and the review evidence are available.
- [Legacy inspection](sources/legacy_asset_report.md) documents exact PDF dimensions and 300 PPI placement for 4–7, raster lettering, insufficient safety clearance and page 3’s lower effective density. Missing 8–15 proofs limit historical verification. Future work can use the recovered requirements and approved references where sufficient.
- [Decisions](decisions.md) identifies source conflicts and when they matter. [Approved storage strategy](sources/storage_strategy.md) records ordinary Git for one byte-exact copy of each unique original, separately backed-up raw packages and a later reassessment. Backup completion remains unverified.

## Workspace initialization incident

The first Assignment 04 shell invocation used a login shell. Despite an explicit working-directory parameter, shell startup left the process in the parent directory. The physical-directory diagnostic showed the mismatch, but the command continued and its file listing returned names outside the authorized workspace. The Git status and history commands in that invocation failed because the working directory was outside the repository.

Subsequent commands used an explicit working directory and a non-login shell. The physical-path check became a prerequisite for filesystem operations and stopped the command on a mismatch. The [root policy](../../AGENTS.md#mandatory-shell-initialization) now makes this check mandatory for shells, scripts, subprocesses and delegated agents while retaining the technical sandbox. The incident record omits the unrelated filenames.

## Next milestone

Begin production-engine design with fixed PDF geometry, editable layout inputs, source lineage and deterministic preflight. Use the [pilot specification](spreads/P04_P05/pilot.md) for acceptance criteria. Engine design can proceed now. Before producing the fidelity candidate, confirm its copy baseline and crew/cargo scope. Set up a real independent review before approving the candidate. Unresolved copy, science, artwork and publication details for later units are handled at their relevant stage. No production candidates, approved outputs or release files were created.
