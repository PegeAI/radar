# 贡献指南 · Contributing

先运行下列离线检查。请说明改动，附最小虚构样例与回归测试。仅提交有权按本项目 MIT 许可授权的内容。请勿提交真实快照、账号、配置、访问令牌或日志。安全问题按 [安全说明](SECURITY.md) 私下报告。

Run the offline checks below. Include a small synthetic example and regression test. Submit only material you have the right to contribute under MIT. Keep actual snapshots, credentials, personal data and logs out of the repository.

```sh
python3 -B -m unittest discover -v
python3 -B check_bundle.py
```

## Agent 开发规范 · Agent contributions

- 公开 Issue 用于可复现的问题、功能建议和兼容性讨论。请只写用户能验证的行为、版本、环境、最小复现和预期结果。
- 任务分派、排期、未发布计划和内部验收请在非公开渠道处理。公开侧不得引用私有任务、链接或内部编号。跨仓库关联只从非公开侧指向公开技术讨论。
- 使用独立分支，提交草稿 PR，说明技术变化、测试、限制和回退办法。提交前检查分支名、提交历史、标题、评论、截图、附件和构建产物。草稿也公开。发现敏感内容请停止传播并按 [安全说明](SECURITY.md) 私报。
- 只使用合成数据，保留许可、文件白名单及安全检查。未经维护者审核不得合并、发布、部署或更改可见性。

Keep public issues and pull requests reproducible and user-facing. Coordinate assignments, schedules, unreleased plans and sign-off privately. Never link to private work from public content. Use a separate branch and draft PR with tests, limitations and rollback steps. Check commit history, titles, comments, attachments and artifacts before posting. Drafts are public too. Use synthetic data, preserve licensing and bundle checks, and report sensitive material privately via [SECURITY.md](SECURITY.md). Leave merging, releases, deployment and visibility changes to authorized maintainers.
