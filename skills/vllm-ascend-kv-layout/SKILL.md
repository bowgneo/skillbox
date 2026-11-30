---
name: vllm-ascend-kv-layout
description: 仅在用户显式调用 $vllm-ascend-kv-layout 或明确点名使用本 skill 时启用。沿 vLLM Ascend 源码追踪各模型的 cache entry、调度分组、张量分配和块内布局，绘制可编辑的 Excalidraw 手绘图。
---

# vLLM Ascend KV Cache Layout

默认用中文讨论，图内使用英文。分析请求按用户指定范围回答。绘图默认交付原生、可离线打开的 `.excalidraw` 文件。新图参考[手绘排版约定](references/drawing.md)和[分组和布局示例](references/worked-example.md)。修改已有图时，以用户最新保存的文件为底稿，保留手工修改的文字、位置、对象与连线。

## 从模型前向追到物理布局

1. **确定实际走的代码。** 从用户指定的分支或工作树开始。同时定位与目标版本配套的 vLLM 源码，以核对上游接口和 Ascend 覆盖路径。记录影响结果的版本、模型配置、后端、并行切分、cache dtype 和 block size。检查模型专属 builder 是否命中，以及后续 worker 使用了哪条分配路径。阶段或硬件改变布局时，分别给出相应配置。缺少运行参数时可先画已确定的部分，将依赖项标在对应尺寸或连线上。
2. **列出执行层和 cache entry。** 顺着模型构造和 forward 展开执行顺序，区分执行层、物理权重、缓存的写入层与读取层。以注册到 cache spec 的实际名字识别 entry。为每种 entry 记下所属层、保存的内容、生命周期、读取方。Top-K 位置、hidden state 等临时结果单独追踪其生产者和消费者。遇到重复前向，查清第二遍读取哪一层的哪种数据，以及本遍又写入什么。
3. **从 entry 找 group 和 tensor slot。** 在当前分支搜索 `get_kv_cache_spec`、`get_kv_cache_groups`、`kv_cache_groups`、`kv_cache_tensors` 和模型自己的 cache planner。找到 `KVCacheTensor` 的成员字段（如 `layers`）和实际构造顺序。从成员顺序、分组条件和 tensor 构造循环，还原每个 entry 的 group、manager、block table、slot 及 slot 成员。slot 编号采用构造结果的下标。记录用于判定共享的条件，包括 owner、page size、布局或该分支使用的其他 key。相同 dtype、页大小或 stride 只能作为候选线索。
4. **沿 slot 找到字节。** 从 worker 的分配和绑定追到 `get_kv_cache_shape`、`view`/`as_strided`，再核对 cache 写入、pack 或读取内核使用的地址。确认一个描述符对应几次分配、各 view 的底层 storage、offset、shape 和 stride。确定 block、token、head、字段和量化 scale 在地址上的先后次序。PyTorch 的 view stride 通常以元素计，换算为字节后再与 planner 的字节步长比较。对存在 `offset/layer_stride/block_stride` 的实现，核对 `offset + member_index × layer_stride + block_id × block_stride`，其中 `member_index` 取描述符内的成员序号。
5. **算清楚单块。** 对每个字段写出 dtype、元素数和字节数，从一个 token（或实际存储单元）推到一页。量化分组、scale、压缩比、rank 本地 head 数、对齐和 padding 按实现计入。区分字段有效字节、entry 页大小、物理 block stride 及底层分配总量。共享底层分配按实际 storage 去重。默认按十进制 kB 书写完整等式；若使用 KiB，按 1,024 B 换算。

先在工作笔记中串通一行 **执行层 → 权重 → entry → group → slot → block ID → 字段**。对独占、共享和辅助状态各选一个实际存在的例子，并保留关键文件与函数名，便于复核。

## 不同模型怎样画

- 对**全历史、滑窗或循环模型**，确认窗口长度、block ID 的分配和回收范围。把权重复用、前层 Top-K 结果复用、历史 KV 的读取、底层 tensor 共享分别落实到对应对象上。只有 allocator 和消费端都支持的绑定才画成共享边。
- 对**混合 attention、压缩 cache、状态或 ring buffer**，按实现标明计量单位。一个 scheduler block 可能包含多个 kernel block。辅助状态也可能按请求或 ring slot 分配。分别核算并画出映射。若模型只有一种 entry 或一个 group，保留简图即可。
- 对**多种量化格式**，各格式沿同样的层级展开。分别确认 K、V、NoPE、RoPE、scale 等实际存在的字段，以及它们是独立分配、同一页内分区，还是逐 token 打包。目标为原生布局时，offload 轮转或 stride 分桶仅在用户要求讨论方案时另画，并标为方案。

## 交付前核对

- 用配置枚举执行层和 entry，对照 planner 输出或其构造逻辑核对 group 数、成员、slot 顺序及共享关系。显式标出图中使用的示例 block ID。容量按实际字段独立重算一次。
- 本地打开成图或从 Excalidraw 导出预览，检查文本、对齐、每处省略号和曲线两端。抽查一条从执行层到 block 字段的路径。共享的两个 entry 应能在同一视图追到同一 slot。图能独立阅读，元素和连接仍可编辑。
- 交付时链接成图，指出决定分组、共享或布局的源码入口。对于静态推导或尚缺依据的运行配置，说明验证范围。
