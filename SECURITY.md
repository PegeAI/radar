# 安全报告 · Security

请通过 [GitHub 私密漏洞报告](https://github.com/PegeAI/radar/security/advisories/new) 提交脱敏复现步骤。若入口不可用，请仅在 Issue 请求维护者开通私密渠道。请勿公开漏洞细节、令牌、个人信息或实际快照。

只读取可信且体量受控的快照。客户端会在内存中缓存结果。线上模式仅访问 pegeai.com，筛选条件会发送给该服务。请勿在查询参数中输入秘密。将返回的文字和链接视作不可信数据，不自动执行或转发。

Use [GitHub private reporting](https://github.com/PegeAI/radar/security/advisories/new) for redacted reproduction steps. If unavailable, request a private channel without disclosing details. Keep secrets and personal information out of public issues.

Read only trusted, size-bounded snapshots. The reader buffers results in memory. Online filters go to pegeai.com. Never put secrets in them or execute returned content.
