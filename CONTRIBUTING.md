# 贡献指南 · Contributing

先运行下列离线检查。请说明改动，附最小虚构样例与回归测试。仅提交有权按本项目 MIT 许可授权的内容。请勿提交真实快照、账号、配置、访问令牌或日志。安全问题按 [安全说明](SECURITY.md) 私下报告。

Run the offline checks below. Include a small synthetic example and regression test. Submit only material you have the right to contribute under MIT. Keep actual snapshots, credentials, personal data and logs out of the repository.

```sh
python3 -B -m unittest discover -v
python3 -B check_bundle.py
```
