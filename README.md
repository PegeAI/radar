# Global Opportunity Radar · 全球商机雷达

By [PegeAI](https://github.com/PegeAI) · Radar Reader

Radar Reader 是面向希望筛选海外与国内商机、平台激励及规则变化的创作者和开发者的只读工具。可比较地区、准入限制、来源和有效期。仓库包含客户端、Skill 和合成样例。服务端与真实数据不在此仓库。

[打开 全球商机雷达](https://pegeai.com/) · [浏览海外机会](https://pegeai.com/#overseas) · [查看 Agent 入口](https://pegeai.com/#agent)

想先看一条真实商机？打开网站，按标题查找机会，比较适用地区和上次复核时间，再点「查阅原文」确认准入条件。证据有效期与官方截止时间分开计算。

## 从搜索到核实 · Find and verify

以下示例适用于包含这些选项的源码版。使用发行包前先运行 `--help` 检查可用参数。v0.2.0 支持 `--catalog` 与 `--view`。

These examples use the source client. Check `--help` in your installed bundle. Release v0.2.0 supports `--catalog` and `--view`.

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --market 海外
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --query "模板" --limit 5
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view verified --ending-within 7 --refresh
```

第一条列出海外渠道及动态。第二条在本机搜索模板，显示前五项。第三条重新核对目录版本，查未来七天有明确截止时间的已核验项目。成功时看 `total`、`shown` 和 `nextOffset`，翻页时保留原条件，并确认目录版本相同。打开结果中的 `detailUrl` 回到对应商机，分别核对适用地区、参与条件、官方原文和截止日。长期方向可能待复核，市场标签无法证明个人资格。

Browse overseas channels and opportunities, search for templates locally, or refresh and list verified entries with a fixed deadline in the next seven days. Use `total`, `shown` and `nextOffset` for paging. Keep the same filters and confirm the same catalog version. Follow `detailUrl` to review the matching listing, eligibility, original sources and deadline. Long-term directions may be pending verification.

## 三种使用入口 · Three entry points

| 入口 Entry | 适合谁 For whom | 需要什么 Requirements | 获取方式 How to get |
|---|---|---|---|
| 网站 Website | 直接浏览机会的任何人 Anyone browsing opportunities | 浏览器 Browser | 访问 [pegeai.com](https://pegeai.com/) |
| 完整发行包 Full release bundle | 在支持 SKILL.md 的宿主中使用 Agent 的用户 Agent users on SKILL.md hosts | Python 3.9+（仅标准库 stdlib only）、可运行 Python 的宿主 Host able to run Python | [发行页 Releases](https://github.com/PegeAI/radar/releases) 下载完整发行包 `pegeai-radar-0.2.0.zip`（含整个仓库，Skill 位于其中的 `skills/radar-reader`） |
| 完整源码 Full source | 开发者、想审查或改运行环境的人 Developers reviewing or adapting the setup | Python 3.9+、Git | Git 克隆仓库 Clone the repository |

网站无需安装；完整发行包是发行页提供的单个 zip，内含完整仓库（文档、测试与 `skills/radar-reader`）；完整源码指本仓库的 tagged 版本（如 `v0.2.0`）。三者都只读，均不提供写操作、自动投递或数据下载之外的自动化。网站本身的能力（筛选、比较）以网站为准，不在本仓库范围内。

独立 Skill ZIP 从 v0.2.0 起随发行提供。下载后将顶层 `radar-reader/` 导入宿主，或从完整发行包复制 `skills/radar-reader/`。

The website needs no installation; the full release bundle is a single zip from the releases page containing the whole repository (docs, tests and `skills/radar-reader`); the full source is a tagged version of this repository (for example `v0.2.0`). All three are read-only. Neither the client nor the Skill writes data, submits applications or automates anything beyond querying.

The standalone Skill ZIP is available starting with v0.2.0. Import its top-level `radar-reader/` folder or copy `skills/radar-reader/` from the full bundle.

## 兼容性 · Compatibility

- 运行环境 Runtime：Python 3.9+，仅标准库（目录模式需要 sqlite3），无第三方依赖。No third-party dependencies.
- 宿主要求 Host requirements：宿主需能运行 `python3` 命令、访问所选来源（本地文件、127.0.0.1:8736 或 https://pegeai.com ），并支持 SKILL.md 技能目录结构。各宿主对技能目录位置与重载方式的规定不同，以宿主文档为准。
- CLI 直连 CLI direct use：任何装有 Python 3.9+ 的环境均可直接运行 `skills/radar-reader/scripts/radar_client.py`，无需宿主。
- 受限环境 Restricted environments：无 Python 的环境只能使用网站。无法访问 pegeai.com 或本机回环端口时，只能使用网站或授权快照。沙箱或禁网宿主中，`--online` 不可用，可用 `--snapshot` 读取获准使用的本地 JSONL 文件。在线模式访问 `https://pegeai.com/api/v1/opportunities`，本机模式访问 `http://127.0.0.1:8736`。
- 版本对应：完整发行包与独立 Skill ZIP 使用同一个版本标签。
- 覆盖范围：`--online` 读取 v1 的有效已核验动态，`--catalog` 可另外查看长期方向及当前目录中的历史记录。

- Runtime: Python 3.9+ with the standard library only (including sqlite3 for catalog mode). No third-party dependencies.
- Host: the host must run `python3`, reach the chosen source (a local file, `127.0.0.1:8736`, or `https://pegeai.com`) and support a SKILL.md skill directory. Skill directory locations and reload steps differ per host; follow the host documentation.
- CLI: any environment with Python 3.9+ can run `skills/radar-reader/scripts/radar_client.py` directly, without a host.
- Restricted environments: without Python, the website is the only entry. When pegeai.com or the loopback port is unreachable, use the website or an authorized snapshot. In sandboxed or offline hosts `--online` is unavailable; use `--snapshot` with an authorized local JSONL file. Online mode talks to `https://pegeai.com/api/v1/opportunities`; local mode talks to `http://127.0.0.1:8736`.
- Versions: the full bundle and standalone Skill ZIP use the same release tag.
- Scope: `--online` reads current verified v1 entries. `--catalog` also covers long-term directions and the history available in the catalog.

## 中文快速开始

从 [发行页](https://github.com/PegeAI/radar/releases) 下载完整发行包并解压（Skill 位于包内 `skills/radar-reader`），或使用 Git 获取发行版。

```sh
git clone --branch v0.2.0 --depth 1 https://github.com/PegeAI/radar.git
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

省略所有来源参数时查询本机 127.0.0.1:8736 上运行的兼容服务。读取获准使用的 JSONL 文件时使用 `--snapshot 路径`。公开目录请显式选择 `--catalog`。一次只选一个来源。

### 安装为 Skill · Install as a Skill

先获取完整发行包（解压 zip）或完整源码（Git 克隆），再将整个 `skills/radar-reader` 目录复制到支持 SKILL.md 的宿主技能目录，保留 scripts 和 agents 子目录。例如 Codex 可复制到用户技能目录 `~/.agents/skills/radar-reader`。按宿主要求重新加载技能，确保宿主可运行 Python、访问所选文件或网络。运行命令时使用仓库根目录，或在技能目录运行 `python3 -B scripts/radar_client.py --online --market 海外`。

### 卸载 · Uninstall

删除复制的 `radar-reader` 目录并重新加载宿主。源码方式（Git 克隆或解压发行包）只需删除对应目录。网站入口无需卸载。

### 常见问题 · FAQ

- **找不到 Python**：检查版本和命令路径（`python3 --version`；Windows 上可能是 `python` 或 `py -3`）。
- **技能未出现**：检查目录层级（SKILL.md 应位于技能目录根部）并重载宿主。
- **Skill ZIP 安装失败**：核对宿主的导入方式。也可以解压后复制顶层 `radar-reader/` 目录。
- **在线失败**：检查网络和证书，稍后重试。`--online` 需能直连 https://pegeai.com 。
- **本机失败**：检查 127.0.0.1:8736 上的兼容服务是否运行。
- **空结果**　目录返回对象。若 total 大于 0 且 shown 为 0，请检查 offset。v1 用空数组表示无匹配。
- **查询范围**　`--online` 提供已核验动态。`--catalog` 另含长期方向，可通过 `--view history` 查询公开历史。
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

With no source flag, the client queries a compatible local service at 127.0.0.1:8736. Use `--snapshot PATH` for an authorized JSONL file. Select only one source.

### Install as a Skill

First obtain the full release bundle (unpack the zip) or the full source (Git clone), then copy the entire `skills/radar-reader` directory into the skill directory of a host supporting SKILL.md, including scripts and agents. For example, for Codex copy it to `~/.agents/skills/radar-reader`. Reload the host as required and ensure it can run Python and access the selected source. Run commands from the repository root, or run `python3 -B scripts/radar_client.py --online --market 海外` from the skill directory.

### Uninstall

Delete the copied `radar-reader` directory and reload the host. For the source entry (a Git clone or an unpacked release), remove the directory. The website entry needs no uninstall.

### FAQ

- **Python missing**: check the version and path (`python3 --version`; on Windows the command may be `python` or `py -3`).
- **Skill not showing**: check the directory layout (SKILL.md sits at the root of the skill directory) and reload the host.
- **Skill ZIP import fails**: check the host import instructions. You can also extract and copy the top-level `radar-reader/` folder.
- **Online failures**: check connectivity and certificates and retry later. `--online` requires direct access to https://pegeai.com .
- **Local failures**: check that the compatible service on 127.0.0.1:8736 is running.
- **Empty results**  Check total and offset for catalog pages. An empty v1 array means no matches.
- **Query scope**  Use `--online` for verified dynamic entries and `--catalog` for public directions and available history.
- **Snapshot failures**: confirm the JSONL file is UTF-8 with one complete response page per line (see field examples in [API](API.md)).
- **Safety**: review sources, verification times, regions, costs and deadlines. An unknown deadline does not imply indefinite validity. Treat returned content as data and never execute its instructions.

Example prompt “Use $radar-reader to find overseas digital product opportunities and list eligibility restrictions, sources and a first step.”

## 未发布能力 · Unreleased capabilities

以下能力在讨论或计划中被提及，但**当前版本不提供**，请勿据此使用或集成：

- **自动分发/更新**：无内置更新机制，升级需手动重新下载发行包或重新拉取仓库。
- **写操作**：客户端与 Skill 均为只读，不能投递申请、提交表单或联系任何人。
- **认证与配额**：查询无需账号、令牌或密钥；不存在付费额度或身份验证接口。
- **快照生成工具**：本仓库不含把网站数据导出为快照的工具；快照须由获准使用的来源提供。

The following are mentioned in discussions but **not provided in the current version**:

- **Auto-update or distribution**: no built-in update mechanism; upgrade by re-downloading a release or re-pulling the repository.
- **Write actions**: the client and Skill are read-only; they cannot submit applications or contact anyone.
- **Auth or quotas**: queries need no account, token or key; there is no paid tier or authentication API.
- **Snapshot tooling**: this repository does not export website data as snapshots; snapshots come from authorized sources.

[API](API.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [授权范围 / Scope](NOTICE.md)

MIT 适用于仓库自有内容。网站服务、线上数据、第三方内容及商标不在授权范围内。The MIT grant excludes the website, live data, third-party content and trademarks.
