# 从模型前向追到缓存布局

从用户指定的框架、分支和后端开始。记下会改变结果的模型配置、并行切分、cache dtype、block size 和执行阶段。定位这一配置真正使用的 planner、allocator 和消费端。在 vLLM Ascend 上，同时检查相配的上游 vLLM 接口和 Ascend 覆盖路径。

1. **执行层与 entry。** 沿 forward 展开执行顺序，把执行层与物理权重对应起来。查每种 entry 的注册名、保存的字段、写入层、读取层和生命周期。循环段需查清第二遍取哪一层的历史、又写入哪份缓存；Top-K 位置和 hidden state 等中间结果也各自追到生产者和消费者。
2. **调度分组与存储。** 查分组条件、每组的 block table，以及 allocator 给每个 entry 的底层 storage 和 slot。vLLM 可从 `get_kv_cache_spec`、`kv_cache_groups` 和 `KVCacheTensor.layers` 入手，按构造顺序还原编号。对其他框架，从实际管理页面的对象追到分配和绑定位置。遇到相同 stride 或页大小，继续核对底层分配标识和字节范围，区分同一分配的不同视图与相同视图。
3. **block 内布局。** 从分配、reshape、view 追到写入和读取内核，核对 block、token、head、字段与 scale 的地址顺序。区分独立 buffer、单页内分区和逐 token 打包。实现若有三种偏移，核算 `offset + member_index × layer_stride + block_id × block_stride`；PyTorch stride 先从元素换成字节。
4. **容量。** 按字段列元素数和 dtype，从一个 token 或实际存储单元推到一页。计入量化分组、scale、rank 本地 head 数和 padding。分别写清有效载荷、页大小、物理步长以及去重后的分配总量。默认用十进制 kB，KiB 按 1,024 B 换算。

滑窗模型核对有效窗口与页的回收边界；压缩 cache、状态或 ring buffer 采用真实存储单元，一个调度块可能包含多个内核块。比较 BF16、量化或其他布局时，用相同层级展示各自的字段、buffer 数和地址顺序。共享边分别注明权重、位置、历史 KV 读取或存储共享。

核对时选一个真实 entry，从执行层追到分组、slot、示例 block ID 和字段。总览用实际的层数、entry 数和去重口径；局部问题只给相关路径。
