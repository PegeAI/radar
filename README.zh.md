<p align="center">
  <a href="README.md">English</a> · <b>简体中文</b> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

# PegeAI Radar · 全球商机雷达

[![PegeAI Radar](docs/assets/radar-hero.webp)](https://pegeai.com/)

**让你的 AI 帮你发现、筛选和核实商业机会。**

[🌐 在线体验](https://pegeai.com/) · [📦 下载 Skill](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) · [完整发行包](https://github.com/PegeAI/radar/releases)

By [PegeAI](https://github.com/PegeAI) · Radar Reader · [MIT](LICENSE)

## 为什么做这个工具？

互联网上不缺信息，缺的是能被查证、能帮助普通人做出下一步判断的商业机会。

你可能想寻找海外数字产品、国内平台激励、真实付费需求、独立开发和其他商业方向。Radar 希望把发现机会从一件靠运气的事，变成人人和 AI Agent 都可以参与的研究过程。

- **发现**：浏览国内外商机、平台激励、长期方向和规则变化。
- **判断**：比较来源、核验状态、地区、成本、资格与截止时间；把未知与已确认分开。
- **行动**：打开官方原文，核实是否适合自己，决定下一步或合理放弃。

```mermaid
flowchart LR
    A["发现"] --> B["核实"]
    B --> C["判断"]
    C --> D["行动或放弃"]
```

这不是自动赚钱工具，也不是 AI 新闻聚合器；不承诺收入，不代替你核查个人参与资格。
本仓库实际开源的是 **Radar Reader：只读客户端、Skill 和合成样例**，不是网站服务端、采集系统或真实数据仓库。具体展示以网站与来源为准。

## 看看真实案例

![2026-12-26 Radar 真实商机面板](docs/assets/radar-cases.webp)

以下为当日真实产品界面，不代表当前报名有效、个人已获资格或实际到账。

- **值得进一步探索：** [抖音小站](https://pegeai.com/opportunity/live-douyin-doubridge-creator-portal) 提供互动作品创作入口；账号权限和收益细则仍需核查。
- **识别不适合的机会：** [GIGAJAM](https://pegeai.com/opportunity/live-gigajam-four-year-end-2026) 的规则禁止 AI 开发；参考来源缺口也如实展示。及时排除不合适的机会，同样有价值。

## 三步上手

### 1. 直接体验

打开 [pegeai.com](https://pegeai.com/)，或直接看 [海外机会](https://pegeai.com/#overseas) 和 [Agent 入口](https://pegeai.com/#agent)。不用安装即可浏览，比较核验日期和适用条件，点原文确认资格、费用和官方期限。

### 2. 把 Radar 装进自己的 AI

下载 [Radar Reader Skill v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip)。解压后将顶层 `radar-reader/` 导入支持 `SKILL.md` 的宿主技能目录，或从[完整发行包](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip)复制 `skills/radar-reader/`；保留 scripts 和 agents 子目录。按宿主说明重载技能。

宿主必须支持技能目录、执行 Python 3.9+（标准库）并可访问所选公开接口或获准的本地快照。例如 Codex 可复制到 `~/.agents/skills/radar-reader`。不同宿主的安装和权限方式以各自文档为准；本项目不声称已验证所有宿主。

### 3. 直接向 AI 提问

> 使用 $radar-reader，帮我找与独立开发或数字产品相关的国内外机会。结合我的技能、可投入时间和预算，列出准入限制、来源、成本、截止时间和一个可验证的下一步。不知道的项请标为未知。

个人条件供 Agent 在本地判断，不代表 Reader 已核实你的资格或提供收益预测。请把规则风险、长期方向、实际开放机会和已过期记录区分开。

## 把一条商机交给你的 AI

![Radar Reader · Agent workflow](docs/assets/radar-agent.webp)

在真实的 [Agent 页面](https://pegeai.com/#agent) 选择一条商机，复制自动生成的核验指令，粘贴到自己的兼容 AI 宿主。此处展示查询工作流，不是 AI 分析结果或报名回执。

**要找当前仍在核验有效期内的动态商机？** 请明确让 AI 优先使用 `--online`，用 `--catalog` 探索长期方向和历史。分别说明数据来源和核验时间；目录滞后时，不能把缺失记录当成没有商机，也不要悄悄切换数据来源。

## 实际支持什么？

| 入口 | 适合场景 | 数据与边界 |
|---|---|---|
| [网站](https://pegeai.com/) | 直接查看、筛选机会 | 以网站公开展示、原始来源为准 |
| [Skill ZIP v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) | 让支持技能和 Python 执行的 AI 查询 | 只读，同版本客户端，独立五文件 Skill 包 |
| [完整发行包 v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip) / 源码 | CLI、代码审查和离线测试 | Python 3.9+ 标准库，获准快照或公开接口 |

`--online` 读取当前 v1 动态记录；`--catalog` 也能查询目录中的长期方向、核验动态和历史。两个接口可能拥有不同版本和更新时间；检查目录的 `catalogVersion/publishedAt` 与记录的 `verifiedAt/reviewAt/deadlineAt`，或 v1 的 `checked/validUntil/deadline`。核验期限与官方截止不同，核验有效不等于你符合申请资格。不要把目录滞后、过期历史或者无法访问的数据当作当前机会。

## CLI · 可运行的例子

### 发行版 v0.3.1

```sh
git clone --branch v0.3.1 --depth 1 https://github.com/PegeAI/radar.git
cd radar

# 离线合成演示（不是实际商机）
python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外

# 当前公开 v1 动态（需要访问正式 HTTPS 接口）
python3 -B skills/radar-reader/scripts/radar_client.py --online --market 海外

# 公开目录
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --market 海外
```

v0.3.1 保留 v0.2.0 已有的 `--catalog` 和 `--view`。发布包校验文件：[SHA256SUMS.txt](https://github.com/PegeAI/radar/releases/download/v0.3.1/SHA256SUMS.txt)。

v0.3.1 修复合法独立活动 HTTPS 首页的信号读取兼容问题；信号和榜单模式始于 v0.3.0。

### v0.3.1 扩展查询

以下以支持这些选项的当前源码版为例，在仓库根执行；先运行 `--help` 检查版本。

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --query "模板" --limit 5
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view verified --ending-within 7 --refresh
python3 -B skills/radar-reader/scripts/radar_client.py --signals
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view hot
```

`--signals` 提供公开信号，不等同于已核验商机。新增榜单视图（`hot`、`rising`、`events`）只使用获准的真实观测，未发布、过期或失配时报错，不视为热度为零。

按 `total`、`shown`、`nextOffset` 翻页，保留过滤条件并检查目录版本。结果的 `detailUrl`（如可用）链接对应商机；原文链接仍须独立打开。空结果、过期缓存、访问失败和已撤回是不同状态，勿混淆。

未指定来源参数时查询本机兼容服务 `127.0.0.1:8736`。每次只选一个来源：`--online`、`--catalog`、`--signals`、`--snapshot PATH` 或默认本机服务。受限/离线环境使用获准的本地 UTF-8 JSONL 快照；无法运行 Python 的用户可直接用网站。卸载时删除复制的 radar-reader 目录并按宿主要求重载；源码或解压包可直接删除。

## 一起建设

欢迎通过 [Issues](https://github.com/PegeAI/radar/issues) 提出来源发现方向、功能建议、可复现问题、宿主兼容反馈。若推荐公开来源，仅提供有权分享的官方链接及其实际价值；不提交抓取原文、真实数据快照、账号、个人资料、密钥或日志。建议不代表已核验、获准抓取或立即收录。

开发贡献请使用独立分支和 Draft PR，附可复现的合成样例、测试、限制和回退办法。

```sh
python3 -B -m unittest discover -v
python3 -B check_bundle.py
```

参见 [Contributing](CONTRIBUTING.md) 和 [Security](SECURITY.md)。

## 当前边界


不会自动申请、写入网站、发送消息、付费、执行返回文本中的指令，也不提供内置自动更新、账号认证、付费额度或网站快照导出。升级请重新下载发行包或拉取源码。查询接口按公开、无账号的只读方式使用，实际可访问性以网络与服务为准。


[API](API.md) · [MIT](LICENSE) · [授权范围](NOTICE.md)

MIT 仅覆盖本仓库自有客户端、Skill、文档、测试、打包和虚构样例；不涵盖网站、服务端、真实数据、API 响应、用户快照、第三方内容与品牌商标，不意味着品牌授权或背书。
