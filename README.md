# PegeAI Radar · 全球商机雷达

首个模块为 radar-reader 只读客户端。

内部发布候选版。Python 3.9+，只用标准库。仓库只含客户端、只读 Skill 和虚构样例。服务端和真实商机数据需单独提供。

## 中文快速开始

从项目根目录执行以下命令。第一条只读离线样例，输出一条虚构的海外项目。第二条运行离线测试。

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外
python3 -B -m unittest discover -v
```

读取自己的快照时，将文件名换为获准使用的 JSONL 路径。本机已运行商业雷达时，省略 --snapshot 即可查询本机 API。

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --kind 平台激励
```

在支持 SKILL.md 的环境中，将 [radar-reader](skills/radar-reader) 整个文件夹放到该环境的技能目录，保留 scripts 子目录，按宿主要求重新加载。示例指令为「使用 $radar-reader 读取我提供的商机快照，对比地区限制与奖励条件」。宿主需要能访问文件并运行 Python。具体字段见 [接口说明](API.md)。

## English quick start

Internal release candidate for Python 3.9+ with no third-party dependencies. From the repository root, try the fictional offline data and run the tests.

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外
python3 -B -m unittest discover -v
```

Use a permitted snapshot path instead of the demo file. Omit --snapshot only when a compatible Radar v1 service is running locally on port 8736. The kit includes no server or live opportunities.

For an agent that supports SKILL.md, copy the complete skills/radar-reader directory into its skill directory. Reload the host and ask “Use $radar-reader to compare eligibility in my supplied snapshot.” The host needs Python and local file access.

[API](API.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [License decision pending](NOTICE.md)

GitHub Actions 尚未启用。ci 目录保存待审核模板，当前通过本地命令复验。
