# 可视化报告

## 生成

1. 把核实过的评审结果写成 UTF-8 JSON，放在本次任务独立的临时目录。字段值用用户语言，固定界面为中文。输入只含评审所需的短片段和相对路径，移除密钥、隐私和无关源码。源码和标题用原始纯文本，不写 HTML。
2. 定位本文件所在 skill 的根目录，用 Python 3.9+ 运行 `python -B "<skill-root>/scripts/render_review.py" "<review.json>"`。默认在系统临时目录下生成全新的独立 HTML 并输出绝对路径。指定持久化文件时附加 `-o "<new-file.html>"`，父目录须存在，不覆盖同名文件。无需联网或安装包。
3. 核对生成成功、结论和条目数一致，向用户提供可点击的绝对路径。脚本从 JSON 生成报告，代码判断由评审者完成。若环境无法生成文件，保留文字评审，并用简洁的文本流程图展示关键路径，说明限制。

## 数据格式

以下为虚构的局部评审，数值与文件名仅示意。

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
