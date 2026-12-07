# Clash 分流规则

这个仓库提供 Mihomo 文本规则集。3x-ui 的 Clash 订阅先匹配 `custom/proxy.list` 和 `custom/direct.list`，然后按现有顺序匹配 `upstream/Clash/` 中的 ACL4SSR 规则。策略动作由订阅里的 `RULE-SET` 指定。

- `custom/proxy.list` 记录走代理的域名，包括 Steam 下载服务器。
- `custom/direct.list` 记录直连的域名，包括 B 站 CDN 和微信朋友圈视频资源。
- [冲突报告](SYNC_REPORT.md) 列出两边对同一域名给出不同决策的情况。报告检查精确域名、域名后缀，以及能在这些域名上验证的关键词匹配。

GitHub Actions 每天检查上游。有更新时提交到 `developing`，创建并合并面向 `main` 的 PR。同步 PR 和运行摘要包含当次冲突报告。手动修改也通过 `developing` 的 PR 提交。

每月首次成功校验会更新报告里的月份，让长期稳定的规则集也有维护记录。

`upstream` 是 [ACL4SSR 维护者和贡献者](https://github.com/ACL4SSR/ACL4SSR)发布的规则文件快照，适用 [CC BY-SA 4.0](upstream/LICENCE)。文件保留上游内容，快照来源提交记录在 [upstream/REVISION](upstream/REVISION)。
Mihomo rule providers with ACL4SSR snapshots and explicit domain overrides
