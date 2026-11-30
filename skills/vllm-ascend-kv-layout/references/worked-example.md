# Worked Example

This example uses a fictional 32-token block layout. Its layer names, slot numbers and shapes are illustrative. Derive them from the model implementation when producing a diagram.

## Groups and native slots

| Group | Entry | Physical slot | Contents |
| --- | --- | --- | --- |
| G0 · history | `L2.main` | slot 2 | K and V, both FP16 |
| G0 · history | `L2.k_cache` | slot 8 | FP8 index keys and one FP32 scale per token |
| G1 · window | `L6.window` | slot 2 | K and V, both FP16 |

Suppose the allocator assigns a block ID to one group at a time. Draw both `L2.main` and `L6.window` inside the frame for slot 2. In the slot's block strip, mark an example history page with `b2` above `G0` and an example window page with `b4` above `G1`. Give the two pages equal width. Slot 8 has a single entry and its own frame.

## One token → one block

| Storage | One token | 32-token block |
| --- | --- | --- |
| Main K and V, packed per token | 32 K values × 2 B + 32 V values × 2 B = 128 B | 32 × 128 B = 4,096 B = 4.096 kB |
| Index K buffer | 32 FP8 values × 1 B = 32 B | 32 × 32 B = 1,024 B = 1.024 kB |
| Index scale buffer | 1 FP32 scale × 4 B = 4 B | 32 × 4 B = 128 B = 0.128 kB |

Draw a curve from slot 2's highlighted block to a single strip of `[K | V]` records. Show token 0, token 1, an ellipsis and token 31. For slot 8, draw two strips with matching token offsets because the example allocates K and scale separately. One indexer page uses 1.024 kB + 0.128 kB = 1.152 kB across the two buffers.
