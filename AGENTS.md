# Mandatory workspace security policy

The authorized workspace is the local folder explicitly selected for the Amazon books project, including its subdirectories.



The following restrictions apply to all agents, tasks, skills, scripts and subprocesses:

- Never read, search, list, create, modify or delete user files outside the authorized workspace.
- Never follow symbolic links that lead outside the workspace.
- Never request expanded filesystem permissions.
- Never access personal documents, credentials, environment secrets or unrelated repositories.
- Never install software without explicit user approval.
- Never push changes to GitHub without explicit user approval.
- Never attempt to bypass these restrictions.
- If a task cannot be completed within these boundaries, stop and explain the limitation.
- Apply these restrictions to all delegated agents.

## Mandatory shell initialization

- Explicitly initialize each shell command in the authorized workspace or a known subdirectory. Prefer a non-login shell where supported.
- Before any filesystem listing, traversal, read or write, resolve the physical working directory with `pwd -P` or the platform equivalent. Verify that it is the authorized physical workspace root or a descendant at a path-component boundary. If the check fails or the working directory is outside the workspace, stop the operation.
- Use the workspace path supplied by the session or owner. Never inspect parent directories to discover it.
- Apply these restrictions to scripts, subprocesses and delegated agents. Any change of working directory must pass the same check before filesystem operations resume.
- Keep the technical sandbox restrictions in effect. Physical directory verification is an additional precaution.

Normal execution of installed tools is permitted, provided it respects these restrictions on user data.



These rules remain applicable regardless of the task being performed or the laptop being used.

# Publishing instruction hierarchy

The workspace security policy applies throughout. For publishing requirements, use this precedence from highest to lowest.

1. Applicable [Amazon KDP requirements](standards/amazon_kdp_rules.md).
2. Studio-wide [rules](standards/studio_rules.md), [quality standards](standards/quality_standards.md) and [review policy](standards/review_policy.md).
3. Approved book-specific requirements and visual references.
4. Approved spread-specific requirements.

Before creating, revising or reviewing a spread, load all applicable requirements, the approved visual references and relevant adjacent pages. Verify the edition settings and identify the exact revisions. Report missing or conflicting requirements with the affected scope and sources. Treat affected work as blocked until resolved under the review policy. A lower-level instruction cannot waive a mandatory higher-level rule.

Git and the versioned project files are authoritative for requirements, decisions, references and approvals. Use conversation history for context. Record new approved decisions in the appropriate project file before relying on them as requirements. Keep approved content intact and require a fresh independent review and owner approval for changes. Never report that a review or handoff occurred unless it actually occurred.

# Session Initialization and Context Management

At the beginning of each new session:

- Verify shell initialization under the mandatory workspace security policy. Read root AGENTS.md and ROADMAP.md, then run `git status --short --branch`.
- For a requested page or spread, map its number or title to the applicable production unit. Read the book-level AGENTS.md, edition, Book Bible, unit brief, illustration prompt, reference inventory, tracker and decision history. Load the repository workflow explicitly and use the actual master character artwork and latest documented candidate or reference where applicable. Include required adjacent pages.
- For studio management, read [STUDIO_MANAGEMENT.md](STUDIO_MANAGEMENT.md) and follow its repository map. Start a fresh management conversation with [the management startup prompt](management/startup-prompt.txt). A prior conversation is never required to initialize.
- Resume from the documented state. Ask the owner only for information or essential creative decisions the repository does not resolve. Report any specific missing file or permission that blocks the work. Resolve essential creative decisions before creating artwork.
- Treat repository files as authoritative over historical conversation content. Recover approved requirements from the repository. Avoid loading unrelated books, spreads and large binary assets.

After every material management change, follow [management writeback](STUDIO_MANAGEMENT.md#management-writeback). Preserve the request and consequential follow-ups, decisions and rationale, verification, and unresolved matters. Update the authoritative records, history, roadmap and management index. Historical requests are evidence and confer no present authorization.

At the end of each major assignment, update the roadmap and applicable production tracker, record consequential decisions, document blockers and outstanding work, and leave a concise handover. A fresh session must be able to continue from the repository and its current assignment. For material production changes, regenerate and verify the canonical dashboard under the [dashboard workflow](standards/production_workflow.md#dashboard-updates).

# Execution Efficiency and Local Tool Usage

These mandatory principles apply to all books, agents, skills and delegated tasks.

- Prefer deterministic local software when conventional tools can perform the task reliably. Use them for archive extraction, filesystem operations, checksums, image and PDF processing, format conversion, data validation, layout calculations and Git operations.
- Extract or convert files and data programmatically when possible. Extract embedded PDF images and text directly when screenshots or OCR are unnecessary.
- Prefer existing reliable tools and libraries over rebuilding equivalent functionality. Reuse existing project scripts where available.
- Batch independent deterministic operations where practical. Avoid repeated file reads. Reuse relevant extracts from large documents and binary assets when those extracts are sufficient.
- Load all applicable requirements. Avoid duplicated or irrelevant context. Keep command output and validation reports concise and structured.
- Minimize unnecessary AI image generation. Preserve existing background artwork for typography-only or layout-only changes.
- Use AI reasoning for creative decisions, editorial analysis, visual assessment, scientific verification, conflict resolution and other tasks requiring judgment.
- Preserve correctness, quality, security and required independent review when reducing AI usage.
- Never bypass workspace security restrictions or install software without explicit owner approval.

See [Local tooling](standards/local_tooling.md) for the capability inventory and portable verification commands.
