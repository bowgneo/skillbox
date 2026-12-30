# skillbox

A collection of independently installable skills.

## Catalog

| Skill | Purpose | Invocation |
| --- | --- | --- |
| [Technical Design Sketches](skills/technical-design-sketches/) | Explain software designs, model forward passes, and KV cache layouts through editable hand-drawn diagrams. | Explicit only · `$technical-design-sketches` |
| [Source Study & Technical Blog](skills/source-study-blog/) | Trace a versioned implementation and write a technical article with diagrams and focused code excerpts. | Automatic · `$source-study-blog` |
| [PR Review](skills/pr-review/) | Start with the purpose of a change and why each file changed. Request a deep review for regressions, code smells, and refactoring opportunities. | Automatic · `$pr-review` |

## Repository layout

Each skill lives in `skills/<skill-name>/`. Its `SKILL.md` is the entry point. Optional `agents/` and `references/` folders hold interface settings and supporting material. Keep each skill's resources inside its folder so the directory can be installed on its own.

## Install and use

Copy the folder for each skill you want from `skills/` into `~/.codex/skills/`. To use Technical Design Sketches, include `$technical-design-sketches` in your prompt. Source Study & Technical Blog and PR Review can activate automatically or by name.

PR Review uses Python 3.9+ and the standard library to generate its offline report. Keep the `scripts/` and `assets/` folders alongside `SKILL.md`.

```text
Use $pr-review to summarize this PR and explain the reason for each file change.
Use $pr-review for a deep review of this branch against main. Separate blocking defects from optional refactors.
Use $source-study-blog to trace an export request through this checkout and write an article with a sequence diagram and key source excerpts.
Use $technical-design-sketches to show how the API hands an export job to a worker and when the file becomes available.
Use $technical-design-sketches to sketch this model's forward pass and show both calls to the shared layer.
Use $technical-design-sketches to trace two cache entries from their scheduling groups into blocks in a shared slot.
```
