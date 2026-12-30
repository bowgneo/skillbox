# 可视化报告

## 生成

1. 把核实过的评审结果写成 UTF-8 JSON，放在本次任务独立的临时目录。字段值用用户语言，固定界面为中文。输入只含评审所需的短片段和相对路径，移除密钥、隐私和无关源码。源码和标题用原始纯文本，不写 HTML。
2. 定位本文件所在 skill 的根目录，用 Python 3.9+ 运行 `python -B "<skill-root>/scripts/render_review.py" "<review.json>"`。从本地 Git 提取步骤的 diff 时附加 `--repo "<仓库根目录>"`。默认在系统临时目录下生成全新的独立 HTML 并输出绝对路径。指定持久化文件时附加 `-o "<new-file.html>"`，父目录须存在，不覆盖同名文件。无需联网或安装包。
3. 核对生成成功、结论和条目数一致，向用户提供可点击的绝对路径。脚本从 JSON 生成报告，代码判断由评审者完成。若环境无法生成文件，保留文字评审，并用简洁的文本流程图展示关键路径，说明限制。

## 对比同一场景的修改前后

在初评和深评的 `comparisons` 中优先画最有解释力的调用关系或数据流。先说清可观察差异，再画导致差异的路径。通常只需一张图，独立的逻辑变化可拆成多个可切换的主题。报告会并排显示前后两条时间线，窄屏上下排列，打印时显示全部主题。

1. **选定一个输入或条件**。两边保持相同的输入、配置和版本假设，分别核对基线和 PR head 的关键调用点。比较真实变更。尚未落地的修复只在发现的“建议路径”中展示。只掌握一边、无法确定方向或纯文档修改时省略图并说明原因。
2. **固定参与者**。每个主题的 `title` 用简短的业务名称，`actors` 列 2–4 个模块、对象或阶段。两边共用相同顺序和名称。不要把未改动的调用方排除在图外。`before` 和 `after` 各有一句结论 `caption` 和按实际顺序排列的 `events`。
3. **每条线说清谁做什么**。`kind: "call"` 用实线从调用方指向被调用方，`"data"` 用虚线从数据提供方指向接收方，`"local"` 在 `from` 所在列标注内部计算、分支或异常。`from` 和 `to` 必须匹配参与者名称。`label` 写函数、参数、返回值或条件，尽量一行。函数名太长放入 `source`，用版本、路径、行号或符号提供查证依据。`file` 可填写文件清单中的精确路径，支持定位。
4. **只突出实际差异**。用 `changed: true` 突出删除、新增、移动或改道的步骤。步骤只在一侧出现时，另一侧可用 `null` 占位对齐，避免捏造调用。新入口在旧版确实不存在时用空数组，在标题里说明。用主题的 `note` 补充输入条件和变化的影响。并列路径、可选回退和异常路径需讲明条件，避免误画成必经步骤。

## 从图中步骤展开代码

为每个有依据的步骤写 `diff`，值为顶层 `patches` 的键数组。首项是点击时直接展示的改动，额外项用于切换同一行为的其他改动，例如调用点和被调函数。多个步骤可以共用同一块。为补丁写简短的 `title`、清单中的 `file`，再选一条实际删除行的旧行号 `before` 或新增行的新行号 `after`。上下文行不能用作锚点。

- **本地提交**。将 `base` 和 `head` 填成与评审范围一致的固定提交 SHA，PR 的 `base` 通常为已核实的 merge-base。传入 `--repo` 后脚本按文件读取这两个提交的 Git diff，按行号选块，无需手抄补丁。示例为 `"patches":{"pass":{"file":"planner.py","title":"传递批次","after":23}}`，对应步骤填 `"diff":["pass"]`。只使用自己核对过的版本、路径和行号。
- **已有补丁或工作区**。省略 `--repo`，给每项提供从 `@@` 头开始的一个真实 unified diff 块 `hunk`，保留行首空格、`+`、`-` 和空行。重命名用文件清单中的同一展示路径和原始补丁块。不要用建议代码、伪代码或与步骤无关的邻近改动补齐。下例是可直接渲染的模拟数据。
- **保持上下文准确**。没有变化的步骤可用 `source` 注明原调用点，关联直接影响它的 diff，省略 `changed`，界面会标明关联关系。无可靠补丁时只保留文件定位或来源，在 `gaps` 说明限制。生成前检查选中的片段和上下文不含敏感内容。报告只保存所选块，超过 40 行的块会在目标行附近截取并标明节选。验证每个主题至少一个步骤的路径、行号和增删方向。

## 初评报告

普通初评用 `scope: "overview"`。保留目标与预期行为、真实的文件清单和初步判断。代码按需展开，默认不展示逐行点评或缺陷列表。标题避免重复仓库名。开头用两句短话说明目标和行为变化，具体选项名和边界放到对应文件行。每格优先写一个关键变化或理由，省去“根据提交说明”“推断”等开场词，模板已标记来源。核对范围不重复表格里的文件数、行数和版本号。

```json
{
  "repo": "demo/cache", "title": "为批次增加统一的容量检查",
  "base": "main", "head": "batch",
  "scope": "overview",
  "summary": "原来只能逐条申请空间。批量入口先计算整批所需的块数，目标是避免一部分请求已进入队列，另一部分却没有可用空间。",
  "patches": {
    "batch": {
      "file":"planner.py","title":"整批检查可用量","after":23,
      "hunk":"@@ -19 +19,9 @@\n     return pool.reserve(size)\n+\n+\n+def admit_batch(pool, sizes):\n+    required = sum(sizes)\n+    if required > pool.available_blocks():\n+        return False\n+    pool.reserve(required)\n+    return True"
    }
  },
  "comparisons": [{
    "title": "剩余 3 块，依次申请 2 块和 2 块",
    "actors": ["调用方", "调度器", "缓存池"],
    "before": {
      "caption": "第一条已入队，第二条失败",
      "events": [
        {"from":"调用方","to":"调度器","kind":"call","label":"提交第一条","diff":["batch"]},
        {"from":"调度器","to":"缓存池","kind":"call","label":"申请 2 块","file":"planner.py","diff":["batch"]},
        {"from":"缓存池","to":"调度器","kind":"data","label":"分配成功，余 1 块","diff":["batch"]},
        {"from":"调用方","to":"调度器","kind":"call","label":"再提交第二条","diff":["batch"]},
        {"from":"调度器","to":"调用方","kind":"data","label":"第二条超额","diff":["batch"]}
      ]
    },
    "after": {
      "caption": "先查整批用量，全部拒绝",
      "events": [
        {"from":"调用方","to":"调度器","kind":"call","label":"提交整批","changed":true,"diff":["batch"]},
        {"from":"调度器","to":"缓存池","kind":"call","label":"查询可用量","changed":true,"file":"planner.py","diff":["batch"]},
        {"from":"缓存池","to":"调度器","kind":"data","label":"可用 3 块","diff":["batch"]},
        {"from":"调度器","kind":"local","label":"4 > 3","changed":true,"diff":["batch"]},
        {"from":"调度器","to":"调用方","kind":"data","label":"整批拒绝","changed":true,"diff":["batch"]}
      ]
    }
  }],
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
