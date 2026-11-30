# skillbox

A collection of independently installable skills.

## Catalog

| Skill | Purpose | Invocation |
| --- | --- | --- |
| [vLLM Ascend KV Cache Layout](skills/vllm-ascend-kv-layout/) | Trace model cache entries through scheduling groups and tensor slots to the byte layout of a block. Produce editable Excalidraw diagrams. | Explicit only: `$vllm-ascend-kv-layout` |

## Repository layout

Each skill lives in `skills/<skill-name>/`. Its `SKILL.md` is the entry point, `agents/` holds display and invocation settings, and `references/` contains supporting material. Keep each skill's resources inside its folder so the directory can be installed on its own.

## Install and use

Copy the desired skill directory into your personal skills directory (typically `~/.codex/skills/`). For example, copy `skills/vllm-ascend-kv-layout/` to `~/.codex/skills/vllm-ascend-kv-layout/`. Invoke it by name:

```text
Use $vllm-ascend-kv-layout to trace this model's cache groups and illustrate one block in each layout.
```
