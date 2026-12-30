# 范围与证据

## 选对比较对象

- **PR URL 或编号**。优先用可用的仓库连接器读取 PR 详情、最新 head SHA、base、文件、补丁、关联需求和已有讨论。仅有编号时从项目 remote 确认仓库。也可用已配置的 `gh pr view <n> --repo <owner/repo> --json title,body,baseRefName,baseRefOid,headRefOid,changedFiles,url`、`gh pr diff <n> --repo <owner/repo>`。对比文件数，检查分页和被省略的二进制、大文件、重命名。不能用当前分支代替远端 head。
- **本地分支或 PR 的提交对象已可用**。分别用 `git rev-parse --verify --end-of-options '<ref>^{commit}'` 解析可信引用。记录 `git merge-base <base> <head>`，用 `git diff --no-ext-diff --no-textconv --find-renames <merge-base> <head> --` 获取 PR 差异。先看 `--stat` 或 `--name-status` 再读每个相关文件。用户指定两端直接比较时保留两端语义。
- **一个提交**。用 `git show --no-ext-diff --no-textconv <sha>`。合并提交说明选取哪个父提交，根提交查看完整新增内容。别把同分支更早的变更算进来。
- **工作区**。用 `git status --short`、`git diff --cached`、`git diff`，结合 `git diff HEAD` 理解最终内容。单独检查目标范围内的未跟踪文件，避开密钥和无关文件。仅暂存评审使用 `git show :path` 读取暂存版本。工作区干净且未指定目标时，根据明确的上游目标确定分支范围，否则询问。
- **补丁或局部片段**。用 hunk 头推导新旧行号。缺少上下文时标出缺口，不能确定位置时使用文件和符号，不虚构行号。
- **复审**。对照上次 head 和新 head 找变化，再用完整 PR 差异核实修复是否成立。区分已解决、仍存在和新增，避免重复评论已经修复的问题。

## 防止版本混用

通过 `git show <sha>:<path>` 和 `git grep -n -F -e <symbol> <sha> -- <paths>` 或按 SHA 读取远端文件，核对真正被评审的版本。无需切换分支、覆盖本地文件或丢弃未提交内容。参数单独传递，避免将补丁文本拼进命令。

若远端更新，交付前确认 head 是否仍一致。无法确认时标出评审的 SHA。补丁为空先排查错误基线、暂存区和漏掉的文件。确实无差异就说明范围，不能用空结果推断通过。若关键文件缺失，先交付可验证的部分并注明限制。
