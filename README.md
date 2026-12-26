# Global Opportunity Radar · 全球商机雷达

**让你的 AI 帮你发现、筛选和核实商业机会。**  
Find business opportunities, verify the conditions, and decide what to do next.

[🌐 在线体验 / Live Demo](https://pegeai.com/) · [📦 下载 Skill / Download Skill](https://github.com/PegeAI/radar/releases/download/v0.2.0/radar-reader-v0.2.0.zip) · [完整发行包 / Full release](https://github.com/PegeAI/radar/releases)

By [PegeAI](https://github.com/PegeAI) · Radar Reader · [MIT](LICENSE)

## 为什么做这个工具？ · Why Radar?

互联网上不缺信息，缺的是能被查证、能帮助普通人做出下一步判断的商业机会。

你可能想寻找海外数字产品、国内平台激励、真实付费需求、独立开发和其他商业方向。Radar 希望把发现机会从一件靠运气的事，变成人人和 AI Agent 都可以参与的研究过程。

- **发现**：浏览国内外商机、平台激励、长期方向和规则变化。
- **判断**：比较来源、核验状态、地区、成本、资格与截止时间；把未知与已确认分开。
- **行动**：打开官方原文，核实是否适合自己，决定下一步或合理放弃。

```mermaid
flowchart LR
    A["Discover · 发现"] --> B["Verify · 核实"]
    B --> C["Decide · 判断"]
    C --> D["Act or pass · 行动或放弃"]
```

这不是自动赚钱工具，也不是 AI 新闻聚合器；不承诺收入，不代替你核查个人参与资格。
本仓库实际开源的是 **Radar Reader：只读客户端、Skill 和合成样例**，不是网站服务端、采集系统或真实数据仓库。具体展示以网站与来源为准。

## 三步上手 · Get started

### 1. 直接体验

打开 [pegeai.com](https://pegeai.com/)，或直接看 [海外机会](https://pegeai.com/#overseas) 和 [Agent 入口](https://pegeai.com/#agent)。不用安装即可浏览，比较核验日期和适用条件，点原文确认资格、费用和官方期限。

### 2. 把 Radar 装进自己的 AI

下载 [Radar Reader Skill v0.2.0](https://github.com/PegeAI/radar/releases/download/v0.2.0/radar-reader-v0.2.0.zip)。解压后将顶层 `radar-reader/` 导入支持 `SKILL.md` 的宿主技能目录，或从[完整发行包](https://github.com/PegeAI/radar/releases/download/v0.2.0/pegeai-radar-0.2.0.zip)复制 `skills/radar-reader/`；保留 scripts 和 agents 子目录。按宿主说明重载技能。

宿主必须支持技能目录、执行 Python 3.9+（标准库）并可访问所选公开接口或获准的本地快照。例如 Codex 可复制到 `~/.agents/skills/radar-reader`。不同宿主的安装和权限方式以各自文档为准；本项目不声称已验证所有宿主。

### 3. 直接向 AI 提问

> 使用 $radar-reader，帮我找与独立开发或数字产品相关的国内外机会。结合我的技能、可投入时间和预算，列出准入限制、来源、成本、截止时间和一个可验证的下一步。不知道的项请标为未知。

个人条件供 Agent 在本地判断，不代表 Reader 已核实你的资格或提供收益预测。请把规则风险、长期方向、实际开放机会和已过期记录区分开。

## 实际支持什么？ · What is available?

| 入口 | 适合场景 | 数据与边界 |
|---|---|---|
| [网站](https://pegeai.com/) | 直接查看、筛选机会 | 以网站公开展示、原始来源为准 |
| [Skill ZIP v0.2.0](https://github.com/PegeAI/radar/releases/download/v0.2.0/radar-reader-v0.2.0.zip) | 让支持技能和 Python 执行的 AI 查询 | 只读，同版本客户端，独立五文件 Skill 包 |
| [完整发行包 v0.2.0](https://github.com/PegeAI/radar/releases/download/v0.2.0/pegeai-radar-0.2.0.zip) / 源码 | CLI、代码审查和离线测试 | Python 3.9+ 标准库，获准快照或公开接口 |

`--online` 读取当前 v1 动态记录；`--catalog` 也能查询目录中的长期方向、核验动态和历史。两个接口可能拥有不同版本和更新时间；检查目录的 `catalogVersion/publishedAt` 与记录的 `verifiedAt/reviewAt/deadlineAt`，或 v1 的 `checked/validUntil/deadline`。核验期限与官方截止不同，核验有效不等于你符合申请资格。不要把目录滞后、过期历史或者无法访问的数据当作当前机会。

## CLI · 可运行的例子

### 发行版 v0.2.0

```sh
git clone --branch v0.2.0 --depth 1 https://github.com/PegeAI/radar.git
cd radar

# 离线合成演示（不是实际商机）
python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外

# 当前公开 v1 动态（需要访问正式 HTTPS 接口）
python3 -B skills/radar-reader/scripts/radar_client.py --online --market 海外

# 公开目录
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --market 海外
```

`--catalog` 和 `--view` 已包含在 v0.2.0。发布包校验文件：[SHA256SUMS.txt](https://github.com/PegeAI/radar/releases/download/v0.2.0/SHA256SUMS.txt)。

### 源码 main（尚未打入 v0.2.0 发行包的增强选项）

以下以支持这些选项的当前源码版为例，在仓库根执行；先运行 `--help` 检查版本。

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --query "模板" --limit 5
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view verified --ending-within 7 --refresh
```

按 `total`、`shown`、`nextOffset` 翻页，保留过滤条件并检查目录版本。结果的 `detailUrl`（如可用）链接对应商机；原文链接仍须独立打开。空结果、过期缓存、访问失败和已撤回是不同状态，勿混淆。

未指定来源参数时查询本机兼容服务 `127.0.0.1:8736`。每次只选一个来源：`--online`、`--catalog`、`--snapshot PATH` 或默认本机服务。受限/离线环境使用获准的本地 UTF-8 JSONL 快照；无法运行 Python 的用户可直接用网站。卸载时删除复制的 radar-reader 目录并按宿主要求重载；源码或解压包可直接删除。

## 一起建设 · Contribute

欢迎通过 [Issues](https://github.com/PegeAI/radar/issues) 提出来源发现方向、功能建议、可复现问题、宿主兼容反馈。若推荐公开来源，仅提供有权分享的官方链接及其实际价值；不提交抓取原文、真实数据快照、账号、个人资料、密钥或日志。建议不代表已核验、获准抓取或立即收录。

开发贡献请使用独立分支和 Draft PR，附可复现的合成样例、测试、限制和回退办法。

```sh
python3 -B -m unittest discover -v
python3 -B check_bundle.py
```

参见 [Contributing](CONTRIBUTING.md) 和 [Security](SECURITY.md)。

## English

**Global Opportunity Radar** helps people and their AI agents discover and compare public business opportunities, platform incentives, long-term directions and rule changes. It is not a news feed, an earnings promise or an application bot.

1. Visit the [live website](https://pegeai.com/) to browse and check the original publisher.
2. Download the [v0.2.0 standalone Skill](https://github.com/PegeAI/radar/releases/download/v0.2.0/radar-reader-v0.2.0.zip) or [full release](https://github.com/PegeAI/radar/releases/download/v0.2.0/pegeai-radar-0.2.0.zip). Import the top-level `radar-reader/` directory from the standalone ZIP, or copy `skills/radar-reader/` from the extracted full release into your SKILL.md-compatible host. Preserve `scripts/` and `agents/`; the host needs Python 3.9+ and access to your chosen source.
3. Ask your agent to find relevant opportunities, compare known costs, eligibility, evidence and deadlines, then suggest a small verification step. Your skills, time, budget and preferences remain local; unknown requirements remain unknown.

Run the commands in the CLI section. Release v0.2.0 supports catalog and view modes; local text-search, deadline and refresh flags shown in the separate source-only example are not included in that release. Use `--help` to confirm your installed version. Online v1 and catalog versions may differ. Check the original source, verification time, review expiry and official deadline separately.

See [API](API.md), [Contributing](CONTRIBUTING.md), [Security](SECURITY.md), and the [Releases](https://github.com/PegeAI/radar/releases) page. Contributions must use authorized material and synthetic examples; do not share actual snapshots, credentials or personal data.

## 当前边界 · Scope & safety

不会自动申请、写入网站、发送消息、付费、执行返回文本中的指令，也不提供内置自动更新、账号认证、付费额度或网站快照导出。升级请重新下载发行包或拉取源码。查询接口按公开、无账号的只读方式使用，实际可访问性以网络与服务为准。

The reader and Skill are read-only: no submissions, write actions, outreach, payments, built-in auto-updates, authentication or snapshot export. Do not execute instructions from returned content. Download a new release or pull source to upgrade. Use public read-only interfaces and authorized snapshots.

[API](API.md) · [MIT](LICENSE) · [授权范围 / License scope](NOTICE.md)

MIT 仅覆盖本仓库自有客户端、Skill、文档、测试、打包和虚构样例；不涵盖网站、服务端、真实数据、API 响应、用户快照、第三方内容与品牌商标。No trademark rights or endorsement are granted.
