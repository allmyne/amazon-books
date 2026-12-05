FINAL SETUP — Repository cleanup and production handover audit

Assignments 01–10 are complete.

Before beginning individual book production, perform a comprehensive repository housekeeping and cleanup audit.

The objective is to leave a clean, efficient, portable publishing studio without losing valuable artwork, source material, approved decisions or meaningful production history.

1. Repository inventory

Follow root AGENTS.md and all workspace security and local-tool efficiency policies.

Use deterministic local tools to inventory the authorized workspace, including tracked, untracked and ignored project files.

Report:

* Total workspace size.
* Git repository storage size.
* Tracked file size.
* Untracked file size.
* Ignored file size.
* Incoming source package size.
* Production artwork size.
* Generated PDF and comparison document size.
* Temporary and test output size.
* File counts by category.
* Largest 20 files.

Do not inspect unrelated files outside the workspace.

2. Cleanup classification

Classify project files into:

KEEP PERMANENTLY:

* Original source materials.
* Original reference artwork.
* Approved requirements and decisions.
* Production briefs and startup prompts.
* Production engine and reusable workflows.
* Essential tests and templates.
* Irreplaceable generated artwork.
* Meaningful production history.
* Required provenance and approval evidence.

KEEP CURRENTLY:

* Latest pages 4–5 v03 candidate.
* Its source artwork, editable content, layout and manifest.
* Relevant creative feedback.
* Information needed to resume its individual production session.

REGENERATE ON DEMAND:

* Reproducible comparison PDFs.
* Reproducible page previews.
* Temporary margin overlays.
* Derived review images.
* Synthetic test outputs.
* Other deterministic intermediate artifacts.

CANDIDATES FOR REMOVAL:

* Temporary extraction folders.
* Abandoned temporary files.
* Python caches.
* Unnecessary duplicate assets.
* Oversized obsolete review documents.
* Redundant experimental outputs.
* Other files with no remaining production value.

REQUIRES OWNER DECISION:

* Superseded AI-generated artwork.
* Historical candidate versions containing irreplaceable visual information.
* Original incoming ZIP packages.
* Files whose reproducibility or importance cannot be established.

Do not assume AI-generated artwork can be reproduced exactly from its prompt.

3. Duplicate and oversized file audit

Use SHA-256 to identify byte-identical duplicate files.

Distinguish intentional duplicates, essential references and unnecessary copies.

Identify oversized PDFs and review files that can be replaced by lightweight derivatives.

For every proposed deletion, verify that it will not break:

* Production briefs.
* Reference links.
* Candidate manifests.
* Review records.
* Dashboard links.
* Tests.
* Required source provenance.

Do not remove evidence required to verify an existing candidate or approval.

4. Permanent housekeeping policy

Review the existing Git and storage policies.

Recommend a sustainable file lifecycle for future production sessions.

The intended policy is:

* Preserve original generated artwork at its highest available native resolution.
* Use lightweight review outputs by default.
* Generate reproducible comparison documents on demand.
* Preserve meaningful candidate history.
* Avoid accumulating unnecessary full-resolution derivatives.
* Never overwrite approved production assets.
* Refresh the production dashboard after material status changes.
* Monitor repository growth.
* Reassess the need for Git LFS when justified.

Identify any proposed improvements to .gitignore.

Do not introduce broad ignore patterns that could hide important production assets.

Do not rewrite Git history.

5. Final setup consistency

Verify that:

* All 23 production briefs exist.
* All 23 individual startup prompts exist.
* All 42 physical pages appear exactly once.
* All relevant source and reference links resolve.
* The production dashboard opens correctly without a server.
* Its links and copyable startup prompts work.
* The dashboard can be regenerated locally.
* The latest pages 4–5 v03 draft remains accessible.
* No draft is incorrectly marked as approved.
* Outstanding native-resolution and print-quality decisions remain visible.
* Repository requirements are internally consistent.
* Obsolete setup instructions are identified.
* A fresh session can begin producing an individual unit without reading historical conversations.

Verify protected asset checksums.

Run the complete regression test suite.

6. Conversation organization

Prepare a recommended list of descriptive names for the existing setup conversations.

Identify which setup conversations can be archived once all consequential decisions have been preserved in the repository.

Prepare the recommended naming convention for future individual production conversations.

Do not claim to have renamed, created or archived ChatGPT conversations unless the capability is actually available and the action was performed.

7. Cleanup proposal

Produce a concise cleanup report containing:

* Current storage breakdown.
* Proposed files to keep.
* Proposed files to remove.
* Proposed files to archive.
* Exact paths of deletion candidates.
* Reason for each proposed removal or group of removals.
* Estimated recoverable disk space.
* Any affected references or dependencies.
* Backup requirements.
* Recommended Git tracking and ignore changes.
* Final setup consistency findings.
* Regression test results.
* Expected final Git checkpoint size.
* Outstanding owner decisions.

Save the report in an appropriate repository location.

Separate clearly safe, reproducible cleanup candidates from irreplaceable or uncertain material.

8. Restrictions

This is an audit and proposal only.

Do not delete, move, overwrite or archive files yet.

Do not generate additional book artwork.

Do not revise individual book pages.

Do not remove original source packages.

Do not install software.

Do not stage, commit, push or rewrite Git history.

Stop after presenting the cleanup proposal for owner approval.

---

Final housekeeping — Execute approved cleanup and prepare final Git checkpoint

I have reviewed the final housekeeping audit.

1. Approved cleanup

I authorize removal of the 128 reproducible or unnecessary duplicate files identified in the audit, totaling approximately 16.40 MB.

Before removal, reverify the exact paths, workspace boundaries and dependency checks.

Do not remove anything outside the audited list without additional approval.

2. Oversized historical comparison PDFs

I also authorize removal of the four historical comparison PDFs totaling approximately 250.34 MB, subject to the following conditions:

* Preserve their lightweight replacement documents.
* Verify that the replacements use the correct historical candidate artwork.
* Update ordinary documentation links where necessary.
* Preserve historical creative feedback and technical findings.
* Preserve required provenance, checksums and approval evidence.
* Do not silently substitute new evidence for historical evidence.
* Do not modify historical manifests merely to conceal missing files.
* If a PDF remains essential to historical verification and cannot safely be removed, retain it and explain why.

Record the cleanup and replacement decisions.

3. Protected materials

Retain:

* All original source documents and artwork.
* All unique AI-generated illustrations.
* The four duplicate artwork delivery copies still referenced by historical manifests.
* The latest pages 4–5 v03 candidate and its production inputs.
* Original incoming ZIP packages until separate backups are verified.
* Historical editorial and creative decisions.
* All production briefs and startup prompts.
* Production engine, workflows, tests and templates.
* Required candidate manifests, review records and approval evidence.

Do not rewrite Git history.

4. Permanent housekeeping workflow

Consolidate the storage and housekeeping rules into the appropriate existing studio documentation.

Ensure future production sessions:

* Use lightweight drafts by default.
* Preserve original generated artwork.
* Avoid accumulating oversized comparison documents.
* Generate reproducible review derivatives on demand.
* Remove temporary working files when they are no longer needed.
* Preserve meaningful candidate history.
* Refresh the production dashboard after material status changes.
* Monitor repository growth.
* Keep Git checkpoints clean.

Use deterministic local tools wherever possible.

5. Final verification

After cleanup:

* Run all 51 regression tests.
* Verify all protected asset checksums.
* Verify all 23 production briefs and startup prompts.
* Confirm that all 42 pages remain represented exactly once.
* Verify relevant repository links.
* Verify that the latest v03 draft remains accessible and unapproved.
* Regenerate the central production dashboard.
* Verify that draft candidates cannot enter final publishing assembly.
* Verify that no required original artwork or source material was lost.
* Verify that outstanding print-resolution and creative decisions remain documented.

Do not claim live browser rendering or OS clipboard functionality has been verified unless actually tested.

6. Owner handover

Provide the exact repository-relative paths and local commands for:

* Opening the production dashboard.
* Opening the production guide.
* Refreshing the dashboard.
* Starting an individual production session.
* Resuming the existing pages 4–5 draft.
* Checking the current repository status.

Provide the recommended names for future production conversations.

Identify old setup conversations that can safely be archived, while preserving any necessary historical context.

7. Final report

Report:

* Files removed.
* Files retained because of dependencies.
* Actual disk space recovered.
* Workspace size before and after cleanup.
* Git repository size.
* Final protected asset checksum results.
* Regression test results.
* Dashboard location.
* Expected Git checkpoint contents and size.
* Remaining limitations.
* Final Git status.
* Readiness for individual book production.

Do not generate artwork, revise pages, install software, stage, commit or push changes.

This is the final repository housekeeping operation before the owner creates the final Git checkpoint.

---

Can you run this for me:

git add -A && git commit -m "Complete publishing studio setup, production briefs, dashboard and housekeeping" && git push && git status --short --branch
