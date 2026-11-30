# skillbox

A collection of independently installable skills.

## Catalog

| Skill | Purpose | Invocation |
| --- | --- | --- |
| [KV Cache Design](skills/kv-cache-design/) | Trace model cache groups and physical layouts. Explain or compare sharing, scheduling, and transfer designs in prose or editable Excalidraw diagrams. | Explicit only · `$kv-cache-design` |

## Repository layout

Each skill lives in `skills/<skill-name>/`. Its `SKILL.md` is the entry point, `agents/` holds display and invocation settings, and `references/` contains supporting material. Keep each skill's resources inside its folder so the directory can be installed on its own.

## Install and use

Copy [skills/kv-cache-design](skills/kv-cache-design/) into your personal skills directory (typically `~/.codex/skills/`). Earlier releases used the name `vllm-ascend-kv-layout`. Invoke the current version with `$kv-cache-design`.

```text
Use $kv-cache-design to trace the cache entries in this model and draw the bytes in one block.
Use $kv-cache-design to compare two prefix-sharing proposals and explain when each can release a page.
```
