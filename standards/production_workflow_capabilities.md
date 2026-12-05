# Work capability findings

Verified December 5, 2026 in the Work session attached to the authorized project checkout. Availability depends on the active host and tool configuration.

| Capability | Finding |
|---|---|
| Repository workflow reading and explicit loading | Verified. Work read the Markdown by path, and the fresh reviewer loaded the same instructions without producer history. Use the prompts in the [workflow](production_workflow.md#everyday-use). |
| Native skill catalog | The exposed skills catalog could be listed and its supplied resources read. The repository workflows are provided as Markdown, with no native registration demonstrated. |
| Repository-scoped native loading, automatic discovery and native invocation | Unavailable for these workflows through this session's verified setup. Work denied directory creation at all three target paths under `.agents/skills/` with “Operation not permitted.” Whether a permitted local Codex session can discover repository-scoped skills was not tested. No preference, global skill or registration setting was changed. |
| Delegation and independent fresh context | Verified with the in-session collaboration tool. A separate reviewer was launched with history disabled and received only the authorized root, workflow, synthetic handoff path, expected candidate ID and task constraints. |
| Passing files and structured specifications | Verified using repository-relative references and a structured review task. The reviewer read the same checkout and independently verified the recorded evidence. Cross-laptop transfers and native attachment passing were not needed or tested. |
| Reviewer filesystem isolation | A per-reviewer permission setting was unavailable in the exposed launch interface. The child saw writable workspace access and honored the instruction to return findings without writing. Use an appropriately restricted reviewer environment if enforced read-only access is required. |
| Local production engine | Verified through the CLI environment probe, synthetic render, preflight, handoff and regression tests on the existing installed toolchain. |
| Actual image inspection | Verified by opening local synthetic PDF-derived page, paired and guide PNGs in the reviewer context. |
| AI image generation | The tool was exposed. Runtime generation was deliberately untested. Studio authorization is required for actual artwork generation. |
| Saving generated AI artwork directly in the checkout | Unverified and no supported direct destination was established. The exposed generation tool returns image output without a checkout destination parameter. Before actual production, confirm an authorized delivery method that puts source bytes in the workspace with provenance. The local deterministic engine was able to save synthetic images within the workspace. |

## Delegate or use a separate session

When the fresh-context collaboration capability is exposed and authorized, use a reviewer task with history disabled. Pass the verified workspace path, the explicit review skill path, handoff path, full candidate ID and report destination or return-only instruction. Include the same security policy and command working-directory checks. Do not fork the producer's conversation history. The reviewer must independently verify inputs and inspect the actual pages.

When this capability is absent, open a separate authorized Work or Codex session with the same project files and use the explicit prompt from the [workflow](production_workflow.md#everyday-use). The protocol uses files and local commands, so it has no dependency on agent messaging. The fresh-review test covered this protocol through a delegated context. A separate owner-opened conversation and a real book review were not exercised in this assignment.

Cross-laptop work requires equivalent project permissions, exact artifact revisions and a compatible local renderer. Installation, global configuration, external asset storage and pushes remain subject to owner approval and project policy.
