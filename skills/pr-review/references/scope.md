# 范围与证据

先拿到版本、意图和路径清单。初评只读到能够解释每个文件的程度。对于未说明的文件，先看符号、测试名和同一提交中的关联改动，再按需看小段 diff。深评或专项才系统展开实现和调用方。

## 选对比较对象

- **PR URL 或编号**。优先用仓库连接器读取 PR 详情、base/head SHA、提交摘要和所有文件。仅有编号时从 remote 确认仓库。也可用 `gh pr view <n> --repo <owner/repo> --json title,body,baseRefName,baseRefOid,headRefOid,changedFiles,url` 和 `gh api --paginate repos/<owner>/<repo>/pulls/<n>/files --jq '.[] | [.status, .previous_filename, .filename, .additions, .deletions] | @tsv'`。对照 changedFiles，遇到截断时补页或从本地同一对提交补齐。按需获取某个文件的 patch。初评避免一开始就下载整份 PR diff。不能用当前分支代替远端 head。
- **本地分支或本地已有 PR 提交**。用 `git rev-parse --verify --end-of-options '<ref>^{commit}'` 解析引用。以 `git merge-base <base> <head>` 为起点，比较到 head。用户指定直接比较时保留两端语义。先跑 `git diff --no-ext-diff --no-textconv --find-renames --name-status <start> <head> --` 及对应的 `--stat`。查符号时可按文件用 `git diff --no-ext-diff --no-textconv -U0 <start> <head> -- <path>`，先筛选以 `@@` 开头的块标题。块标题不一定准确，必要时看附近签名与测试名。
- **一个提交**。先用 `git show --format=fuller --name-status --find-renames <sha>`。合并提交明确选取的父提交，根提交按全新增处理。
- **工作区**。先用 `git status --short --untracked-files=all` 和 `git diff --name-status HEAD` 确认最终改动。只看暂存区时用 `git diff --cached --name-status` 及 `git show :path`。单独检查目标范围内的未跟踪文件，避开密钥和无关文件。工作区干净且目标不明时，从明确的上游目标确定分支范围，否则询问。
- **补丁或片段**。按文件头、rename 信息、二进制标记和块标题建清单。纯重命名计一个文件，检查是否同时改了内容。片段不全时只报告可见范围。深评从 hunk 推导行号，位置不确定时给文件和符号。
- **复审**。先看上次 head 到新 head 的变化，标清增量范围。要求核实修复时对照完整 PR 中的相关路径，区分已解决、仍存在和新增。

## 防止版本混用

通过 `git show <sha>:<path>` 和 `git grep -n -F -e <symbol> <sha> -- <paths>` 或按 SHA 读取远端文件，核对真正被评审的版本。无需切换分支、覆盖本地文件或丢弃未提交内容。参数单独传递，避免将补丁文本拼进命令。

若远端更新，交付前确认 head 是否仍一致。无法确认时标出评审的 SHA。补丁为空先排查错误基线、暂存区和漏掉的文件。确实无差异就说明范围，不能用空结果推断通过。若关键文件缺失，先交付可验证的部分并注明限制。
