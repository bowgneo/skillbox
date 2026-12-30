# 可视化报告

## 生成

1. 把核实过的评审结果写成 UTF-8 JSON，放在本次任务独立的临时目录。字段值用用户语言，固定界面为中文。输入只含评审所需的短片段和相对路径，移除密钥、隐私和无关源码。源码和标题用原始纯文本，不写 HTML。
2. 定位本文件所在 skill 的根目录，用 Python 3.9+ 运行 `python -B "<skill-root>/scripts/render_review.py" "<review.json>"`。默认在系统临时目录下生成全新的独立 HTML 并输出绝对路径。指定持久化文件时附加 `-o "<new-file.html>"`，父目录须存在，不覆盖同名文件。无需联网或安装包。
3. 核对生成成功、结论和条目数一致，向用户提供可点击的绝对路径。脚本从 JSON 生成报告，代码判断由评审者完成。若环境无法生成文件，保留文字评审，并用简洁的文本流程图展示关键路径，说明限制。

## 用一幅图讲清变化

初评与深评都优先提供一幅 `diagram`。从主要变化中选 2–4 个要点，能证实先后关系时选 `flow`，并列职责选 `parts`，对比旧方案和新方案时选 `compare`（恰好两项，标签点明前后）。例子见下方。没有足够依据时保留文件说明，不编造流程。旧数据中的 `flow` 仍能展示。

- 每项的 `art` 从内置插画中选择。`config` 表示配置或输入，`layers` 表示模块或层次，`chip` 表示硬件，`queue` 表示队列或请求，`blocks` 表示缓存或分配，`check` 表示校验，`warning` 表示异常。
- `label` 用短语，`note` 可补充一句精炼的细节。`file` 可指向 `files` 中完全相同的路径，点击插画会展开该行。只关联能解释该步骤的文件。无需图片链接、外部脚本或自定义 SVG。
- 首屏保留一个短标题和两句以内的摘要。文件列表默认展示 `change`，用一个短句写主要改动，具体理由放 `why`。核实图、文件清单和文字叙述一致。

## 初评报告

普通初评用 `scope: "overview"`。保留目标与预期行为、真实的文件清单和初步判断。不填写缺陷列表，无需行号、代码片段、严重度或测试结果。标题避免重复仓库名。开头用两句短话说明目标和行为变化，具体选项名和边界放到对应文件行。每格优先写一个关键变化或理由，省去“根据提交说明”“推断”等开场词，模板已标记来源。核对范围不重复表格里的文件数、行数和版本号。

```json
{
  "repo": "demo/cache", "title": "为批次增加统一的容量检查",
  "base": "main", "head": "batch",
  "scope": "overview",
  "summary": "原来只能逐条申请空间。批量入口先计算整批所需的块数，目标是避免一部分请求已进入队列，另一部分却没有可用空间。",
  "diagram": {
    "type": "flow",
    "items": [
      {"art": "queue", "label": "收到一批请求", "file": "planner.py"},
      {"art": "blocks", "label": "计算所需块数", "file": "planner.py"},
      {"art": "check", "label": "整批接收或拒绝", "note": "查看边界用例", "file": "test_planner.py"}
    ]
  },
  "file_count": 2,
  "files": [
    {"path": "planner.py", "status": "修改", "change": "增加整批准入入口。", "why": "调度器需要在入队前一次判断整批能否放下。", "basis": "stated", "added": 8, "removed": 0},
    {"path": "test_planner.py", "status": "修改", "change": "补充满额和超额用例。", "why": "保护刚好用满仍应接收的边界。", "basis": "inferred", "added": 7, "removed": 1}
  ],
  "assessment": "两个文件围绕同一准入规则，改动集中在调度入口和对应测试。",
  "focus": ["批量入口是否和单条入口一样，为每条请求分别计算解码预留？"],
  "checks": ["核对 PR 描述、变更清单、函数签名和测试用例名称。"]
}
```

- `summary` 说明目的、原行为与方案。`assessment` 可写范围是否合理。`focus` 可列 0–3 个有针对性的问题，避免泛泛的测试建议。`checks` 只列实际核对过的材料。
- `files` 一行一个路径，`status` 用新增、修改、删除、重命名等文字，重命名在 `path` 中写旧路径 → 新路径。`change` 写事实，`why` 写目的，`basis` 取 `stated`（描述或提交明示）、`inferred`（根据改动推断）、`unknown`（关联不清，写明不确定之处）。`added` 和 `removed` 是可选的成对行数，未知时都省略。
- `file_count` 填来源声明或完整清单核实的文件总数，未知用 `null`。总数不明或未列完整时用 `gaps` 说明缺口。空差异用 0 和空数组，不推断通过。

## 深评与专项的数据格式

先沿用初评的 `summary`、`file_count` 和 `files`，再补充下方字段。下例只展示局部评审，兼容只有发现详情的旧数据。

```json
{
  "repo": "demo/cache",
  "title": "按可用块数判断请求能否进入队列",
  "base": "main@a1b2c3d",
  "head": "feature@f1e2d3c",
  "scope": "partial",
  "summary": "新增批量入口，两个入口分别计算可用容量。",
  "flow": ["请求", "容量检查", "入队"],
  "checks": ["静态对照两个入口和调用方，手算恰好用满的边界"],
  "gaps": ["只有局部补丁，尚未验证并发预留路径"],
  "findings": [
    {
      "kind": "issue", "origin": "new", "severity": "P1",
      "title": "批量入口拒绝恰好能放下的请求",
      "location": "batch.py:24", "related": ["queue.py:18"],
      "snippet": "return free > size",
      "evidence": "free 和 size 均为 4 时，新路径返回 False，单条路径按约定允许等额分配。",
      "impact": "满额批次会被错误拒绝。",
      "fix": "允许容量相等的情况。",
      "verify": "容量为 4 时，分别提交 3、4、5 个块。"
    },
    {
      "kind": "refactor", "origin": "amplified", "timing": "later",
      "title": "集中管理预留块的扣减规则",
      "location": "batch.py:20", "related": ["queue.py:16", "pool.py:8"],
      "evidence": "两个入口分别读取空闲数和预留数，均在同一池锁内扣减。",
      "impact": "新增预留类型时容易漏掉其中一个入口。",
      "fix": "让两个入口复用池内已有的 available_blocks()。",
      "tradeoff": "当前写法可独立调整两条路径。迁移前需证明两个入口的锁与单位一致。",
      "before": ["两个入口", "分别读取池字段", "各自扣减"],
      "after": ["两个入口", "Pool.available_blocks()"],
      "verify": "覆盖零预留、全预留和动态释放。"
    }
  ]
}
```

## 字段约定

- `scope` 取 `full`、`partial`（证据不全）或 `focused`（专项）。`checks` 列出实际做过的核对，可为静态分析。`gaps` 记未验证的关键范围，后两种 scope 至少写一项。写明尚未执行的关键测试，避免暗示已通过。无问题用 `findings: []`。
- `kind` 取 `issue`、`smell` 或 `refactor`。共用必填 `origin title location evidence impact fix verify`。`origin` 为 `new / amplified / existing / unknown`。`issue` 必填 `severity`（P0/P1/P2），其余类型不带严重度。`refactor` 另填 `timing`（now/later）和 `tradeoff`。`smell` 只需共用字段。
- 可选 `related` 为其他位置数组，`snippet` 为短代码。可选 `flow` 至少两个节点。重构涉及责任转移或调用关系时优先填写成对的 `before` 和 `after`，每个数组描述一条按顺序阅读的真实或建议路径。无可靠关系时省略。
- 只对本次引入或放大的 P0/P1 给出先修复的结论。存在范围限制、验证缺口或归属不明的 P0/P1 时保留提示，写明还需要核对什么。界面支持筛选、搜索、展开证据和打印，打印包含全部发现。
