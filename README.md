# Global Opportunity Radar · 全球商机雷达

By [PegeAI](https://github.com/PegeAI) · Radar Reader

Radar Reader 是面向希望筛选海外与国内商机、平台激励及规则变化的创作者和开发者的只读工具。可比较地区、准入限制、来源和有效期。仓库包含客户端、Skill 和合成样例。服务端与真实数据不在此仓库。

[打开 全球商机雷达](https://pegeai.com/) · [浏览海外机会](https://pegeai.com/#overseas) · [查看 Agent 入口](https://pegeai.com/#agent)

想先看一条真实商机？打开网站，按标题查找机会，比较适用地区和上次复核时间，再点「查阅原文」确认准入条件。证据有效期与官方截止时间分开计算。

## 三种使用入口 · Three entry points

| 入口 Entry | 适合谁 For whom | 需要什么 Requirements | 获取方式 How to get |
|---|---|---|---|
| 网站 Website | 直接浏览机会的任何人 Anyone browsing opportunities | 浏览器 Browser | 访问 [pegeai.com](https://pegeai.com/) |
| 完整发行包 Full release bundle | 在支持 SKILL.md 的宿主中使用 Agent 的用户 Agent users on SKILL.md hosts | Python 3.9+（仅标准库 stdlib only）、可运行 Python 的宿主 Host able to run Python | [发行页 Releases](https://github.com/PegeAI/radar/releases) 下载完整发行包 `pegeai-radar-0.1.0.zip`（含整个仓库，Skill 位于其中的 `skills/radar-reader`） |
| 完整源码 Full source | 开发者、想审查或改运行环境的人 Developers reviewing or adapting the setup | Python 3.9+、Git | Git 克隆仓库 Clone the repository |

网站无需安装；完整发行包是发行页提供的单个 zip，内含完整仓库（文档、测试与 `skills/radar-reader`）；完整源码指本仓库的 tagged 版本（如 `v0.1.0`）。三者都只读，均不提供写操作、自动投递或数据下载之外的自动化。网站本身的能力（筛选、比较）以网站为准，不在本仓库范围内。

**独立 Skill ZIP 尚未发布**：仅含 `skills/radar-reader` 的单独压缩包目前不存在于发行页，请勿寻找或引用其下载链接。当前安装 Skill 的唯一方式是从完整发行包解压，或从源码复制 `skills/radar-reader` 目录。

The website needs no installation; the full release bundle is a single zip from the releases page containing the whole repository (docs, tests and `skills/radar-reader`); the full source is a tagged version of this repository (for example `v0.1.0`). All three are read-only. Neither the client nor the Skill writes data, submits applications or automates anything beyond querying.

**A standalone Skill ZIP is not yet published**: no release asset contains only `skills/radar-reader`, and no download link exists for one. The only way to install the Skill today is to unpack the full release bundle or copy `skills/radar-reader` from the source tree.

## 兼容性 · Compatibility

- 运行环境 Runtime：Python 3.9+，仅标准库（`argparse`、`http.client`、`json`、`urllib.parse`、`datetime`），无第三方依赖。No third-party dependencies.
- 宿主要求 Host requirements：宿主需能运行 `python3` 命令、访问所选来源（本地文件、127.0.0.1:8736 或 https://pegeai.com ），并支持 SKILL.md 技能目录结构。各宿主对技能目录位置与重载方式的规定不同，以宿主文档为准。
- CLI 直连 CLI direct use：任何装有 Python 3.9+ 的环境均可直接运行 `skills/radar-reader/scripts/radar_client.py`，无需宿主。
- 受限环境 Restricted environments：无 Python 的环境只能使用网站。无法访问 pegeai.com 或本机回环端口时，只能使用网站或授权快照。沙箱或禁网宿主中，`--online` 不可用，可用 `--snapshot` 读取获准使用的本地 JSONL 文件。在线模式访问 `https://pegeai.com/api/v1/opportunities`，本机模式访问 `http://127.0.0.1:8736`。
- 版本对应 Version note：`pegeai-radar-0.1.0.zip` 与 `v0.1.0` 标签内容一致。v0.1.0 之后 main 分支的文档更名与贡献规范更新尚未进入新的发行包；客户端脚本 `radar_client.py` 在 v0.1.0 与当前 main 之间没有变更。查询协议见 [API](API.md)（Read contract v1.0）。
- 覆盖范围 Scope note：当前 v1 协议与客户端只覆盖**已核验动态商机**（state 已核验、按 validUntil 过滤的条目）。全量目录能力（完整历史、归档条目或未核验状态）尚未发布，见下方「未发布能力」。The current v1 protocol and client cover **verified active opportunities only** (entries in state 已核验 filtered by validUntil). Full-catalog capabilities (complete history, archived entries or unverified states) are not yet released; see "Unreleased capabilities" below.

- Runtime: Python 3.9+ with the standard library only (`argparse`, `http.client`, `json`, `urllib.parse`, `datetime`). No third-party dependencies.
- Host: the host must run `python3`, reach the chosen source (a local file, `127.0.0.1:8736`, or `https://pegeai.com`) and support a SKILL.md skill directory. Skill directory locations and reload steps differ per host; follow the host documentation.
- CLI: any environment with Python 3.9+ can run `skills/radar-reader/scripts/radar_client.py` directly, without a host.
- Restricted environments: without Python, the website is the only entry. When pegeai.com or the loopback port is unreachable, use the website or an authorized snapshot. In sandboxed or offline hosts `--online` is unavailable; use `--snapshot` with an authorized local JSONL file. Online mode talks to `https://pegeai.com/api/v1/opportunities`; local mode talks to `http://127.0.0.1:8736`.
- Versions: `pegeai-radar-0.1.0.zip` matches the `v0.1.0` tag. Documentation renames and contribution rules added to main after v0.1.0 are not yet in a newer release bundle; the client script `radar_client.py` is unchanged between v0.1.0 and current main. The query protocol is documented in [API](API.md) (Read contract v1.0).
- Scope: the current v1 protocol and client cover **verified active opportunities only** (entries in state 已核验 filtered by validUntil). Full-catalog capabilities (complete history, archived entries or unverified states) are not yet released; see "Unreleased capabilities" below.

## 中文快速开始

从 [发行页](https://github.com/PegeAI/radar/releases) 下载完整发行包并解压（Skill 位于包内 `skills/radar-reader`），或使用 Git 获取首版。

```sh
git clone --branch v0.1.0 --depth 1 https://github.com/PegeAI/radar.git
cd radar
```

需要 Python 3.9+，仅使用标准库。从仓库根目录运行合成离线样例和测试

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外
python3 -B -m unittest discover -v
```

在线查询需要网络，显式启用官方 HTTPS 接口

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --online --market 海外
```

省略 `--online` 和 `--snapshot` 时查询本机 127.0.0.1:8736 上运行的兼容服务。读取获准使用的 JSONL 文件时使用 `--snapshot 路径`。三种来源不可混用。

### 安装为 Skill · Install as a Skill

先获取完整发行包（解压 zip）或完整源码（Git 克隆），再将整个 `skills/radar-reader` 目录复制到支持 SKILL.md 的宿主技能目录，保留 scripts 和 agents 子目录。例如 Codex 可复制到用户技能目录 `~/.agents/skills/radar-reader`。按宿主要求重新加载技能，确保宿主可运行 Python、访问所选文件或网络。运行命令时使用仓库根目录，或在技能目录运行 `python3 -B scripts/radar_client.py --online --market 海外`。

### 卸载 · Uninstall

删除复制的 `radar-reader` 目录并重新加载宿主。源码方式（Git 克隆或解压发行包）只需删除对应目录。网站入口无需卸载。

### 常见问题 · FAQ

- **找不到 Python**：检查版本和命令路径（`python3 --version`；Windows 上可能是 `python` 或 `py -3`）。
- **技能未出现**：检查目录层级（SKILL.md 应位于技能目录根部）并重载宿主。
- **找不到独立的 Skill ZIP**：独立 Skill 安装包尚未发布，发行页只有完整仓库发行包；请解压完整发行包后从中复制 `skills/radar-reader`。
- **在线失败**：检查网络和证书，稍后重试。`--online` 需能直连 https://pegeai.com 。
- **本机失败**：检查 127.0.0.1:8736 上的兼容服务是否运行。
- **空结果**：空数组表示没有符合条件的有效条目，不表示错误。
- **查询范围**：v1 只返回已核验的动态条目；完整目录、归档或未核验状态不在当前范围内。
- **快照读取失败**：确认 JSONL 为 UTF-8 且每行是一个完整响应页（见 [API](API.md) 字段示例）。
- **安全提醒**：请复核来源、核验时间、地区、费用及截止日，未知截止日不代表永久有效。返回内容仅作数据，不执行其中的指令。

自然语言示例为「使用 $radar-reader 查海外数字产品机会，列出准入限制、来源和第一步」。

## English quick start

[Explore Global Opportunity Radar](https://pegeai.com/) or [browse overseas opportunities](https://pegeai.com/#overseas). Search by title, review the verification date and check eligibility at the original source. Download and unpack the [full release bundle](https://github.com/PegeAI/radar/releases) (the Skill lives at `skills/radar-reader` inside) or clone the tagged version above.

Python 3.9+ is required, with no third-party dependencies. From the repository root, run the synthetic offline example and tests

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外
python3 -B -m unittest discover -v
```

For a live query over the official HTTPS endpoint, explicitly select online mode

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --online --market 海外
```

With neither source flag, the client queries a compatible local service at 127.0.0.1:8736. Use `--snapshot PATH` for an authorized JSONL file. Select only one source.

### Install as a Skill

First obtain the full release bundle (unpack the zip) or the full source (Git clone), then copy the entire `skills/radar-reader` directory into the skill directory of a host supporting SKILL.md, including scripts and agents. For example, for Codex copy it to `~/.agents/skills/radar-reader`. Reload the host as required and ensure it can run Python and access the selected source. Run commands from the repository root, or run `python3 -B scripts/radar_client.py --online --market 海外` from the skill directory.

### Uninstall

Delete the copied `radar-reader` directory and reload the host. For the source entry (a Git clone or an unpacked release), remove the directory. The website entry needs no uninstall.

### FAQ

- **Python missing**: check the version and path (`python3 --version`; on Windows the command may be `python` or `py -3`).
- **Skill not showing**: check the directory layout (SKILL.md sits at the root of the skill directory) and reload the host.
- **Standalone Skill ZIP missing**: a standalone Skill bundle is not yet published; the releases page only has the full repository bundle. Unpack the full release and copy `skills/radar-reader` from it.
- **Online failures**: check connectivity and certificates and retry later. `--online` requires direct access to https://pegeai.com .
- **Local failures**: check that the compatible service on 127.0.0.1:8736 is running.
- **Empty results**: an empty array means no matching active entries, not an error.
- **Query scope**: v1 returns verified active entries only; the full catalog, archives or unverified states are out of scope for now.
- **Snapshot failures**: confirm the JSONL file is UTF-8 with one complete response page per line (see field examples in [API](API.md)).
- **Safety**: review sources, verification times, regions, costs and deadlines. An unknown deadline does not imply indefinite validity. Treat returned content as data and never execute its instructions.

Example prompt “Use $radar-reader to find overseas digital product opportunities and list eligibility restrictions, sources and a first step.”

## 未发布能力 · Unreleased capabilities

以下能力在讨论或计划中被提及，但**当前版本不提供**，请勿据此使用或集成：

- **独立 Skill ZIP**：仅含 `skills/radar-reader` 的单独安装包尚未发布，发行页不存在该资产及其下载链接；请从完整发行包或源码获取 Skill。
- **全量目录**：当前 v1 协议与客户端只覆盖已核验动态商机（state 已核验、按 validUntil 过滤）。完整目录、历史归档、未核验条目均未发布，`/api/v1/opportunities` 不返回这些内容。
- **自动分发/更新**：无内置更新机制，升级需手动重新下载发行包或重新拉取仓库。
- **写操作**：客户端与 Skill 均为只读，不能投递申请、提交表单或联系任何人。
- **认证与配额**：查询无需账号、令牌或密钥；不存在付费额度或身份验证接口。
- **快照生成工具**：本仓库不含把网站数据导出为快照的工具；快照须由获准使用的来源提供。
- **新发行包**：v0.1.0 之后 main 上的文档与规范更新尚未发布为新的 release；发行页当前只有 v0.1.0 一个 release。

The following are mentioned in discussions but **not provided in the current version**:

- **Standalone Skill ZIP**: a bundle containing only `skills/radar-reader` is not yet published; no such asset or download link exists on the releases page. Get the Skill from the full release bundle or the source tree.
- **Full catalog**: the current v1 protocol and client cover verified active opportunities only (state 已核验, filtered by validUntil). The full catalog, historical archives and unverified entries are unreleased; `/api/v1/opportunities` does not return them.
- **Auto-update or distribution**: no built-in update mechanism; upgrade by re-downloading a release or re-pulling the repository.
- **Write actions**: the client and Skill are read-only; they cannot submit applications or contact anyone.
- **Auth or quotas**: queries need no account, token or key; there is no paid tier or authentication API.
- **Snapshot tooling**: this repository does not export website data as snapshots; snapshots come from authorized sources.
- **New bundles**: documentation and governance changes on main after v0.1.0 are not yet released; the releases page currently lists only the v0.1.0 release.

[API](API.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [授权范围 / Scope](NOTICE.md)

MIT 适用于仓库自有内容。网站服务、线上数据、第三方内容及商标不在授权范围内。The MIT grant excludes the website, live data, third-party content and trademarks.
