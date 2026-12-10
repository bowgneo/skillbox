# skillbox

A collection of independently installable skills.

## Catalog

| Skill | Purpose | Invocation |
| --- | --- | --- |
| [Technical Design Sketches](skills/technical-design-sketches/) | Explain software designs, model forward passes, and KV cache layouts through editable hand-drawn diagrams. | Explicit only · `$technical-design-sketches` |
| [Source Study & Technical Blog](skills/source-study-blog/) | Trace a versioned implementation and write a technical article with diagrams and focused code excerpts. | Automatic · `$source-study-blog` |

## Repository layout

Each skill lives in `skills/<skill-name>/`. Its `SKILL.md` is the entry point. Optional `agents/` and `references/` folders hold interface settings and supporting material. Keep each skill's resources inside its folder so the directory can be installed on its own.

## Install and use

Copy the skill folder from the catalog into your personal skills directory (typically `~/.codex/skills/`). Earlier releases used the names `kv-cache-design` and `vllm-ascend-kv-layout`. Invoke this version with `$technical-design-sketches`.

```text
Use $source-study-blog to trace an export request through this checkout and write an article with a sequence diagram and key source excerpts.
Use $technical-design-sketches to show how the API hands an export job to a worker and when the file becomes available.
Use $technical-design-sketches to sketch this model's forward pass and show both calls to the shared layer.
Use $technical-design-sketches to trace two cache entries from their scheduling groups into blocks in a shared slot.
```
